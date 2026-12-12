"""Render an animated shot with Blender, review it with its soundtrack, adjust exposure."""
import argparse
import base64
import json
import subprocess
from pathlib import Path

from .client import MODEL, client


def review(api, file_id, audio, frames=()):
    content = [{"type": "input_text", "text": "Review exposure and cut-to-beat sync. Give timestamps. "
                "Return JSON with observations (text), accepted (boolean), exposure_delta (number)."}]
    options = {}
    if file_id:
        content.append({"type": "input_video_reference", "execution": "server", "file_id": file_id})
        options["tools"] = [{"type": "video_read", "execution": "server"}]
    for seconds, frame in frames:
        content.extend([{"type": "input_text", "text": f"Frame at {seconds}s"},
                        {"type": "input_image", "image_url": "data:image/png;base64," +
                         base64.b64encode(frame.read_bytes()).decode("ascii")}])
    if audio:
        content.append({"type": "input_audio", "audio_url": "data:audio/wav;base64," +
                        base64.b64encode(audio.read_bytes()).decode("ascii")})
    response = api.responses.create(model=MODEL, input=[{"role": "user", "content": content}],
                                    **options,
                                    max_output_tokens=1200)
    data = json.loads(response.output_text)
    if type(data["accepted"]) is not bool or not isinstance(data["observations"], str):
        raise ValueError("Invalid review")
    return data


def render_loop(api, directory, audio, passes, blender="blender", hosted=False):
    directory.mkdir(parents=True, exist_ok=True)
    exposure = 0.0
    for number in range(1, passes + 1):
        folder = directory / f"pass-{number}"
        folder.mkdir()
        subprocess.run([blender, "--background", "--factory-startup", "--python-exit-code", "1",
                        "--python", str(Path(__file__).with_name("scene.py")), "--",
                        str(folder.resolve()), str(exposure)], check=True)
        movie = folder / "shot.mp4"
        subprocess.run(["ffmpeg", "-v", "error", "-framerate", "24", "-i",
                        str(folder / "%04d.png"), "-i", str(audio), "-shortest",
                        "-pix_fmt", "yuv420p", "-c:v", "libx264", "-c:a", "aac", str(movie)], check=True)
        if hosted:
            with movie.open("rb") as stream:
                raw = api.files.with_raw_response.create(file=(movie.name, stream, "video/mp4"), purpose="user_data")
            payload = raw.http_response.json()
            file_id = payload.get("data", payload).get("id")
            if not file_id:
                raise ValueError("Hosted video review requires a compatible Files file_id")
            feedback = review(api, file_id, None)
        else:
            cue = folder / "cue.wav"
            subprocess.run(["ffmpeg", "-v", "error", "-i", str(movie), "-vn", "-ac", "1",
                            "-ar", "16000", str(cue)], check=True)
            frames = [((i-1)/24, folder / f"{i:04d}.png") for i in [1, 13, 25, 37]]
            feedback = review(api, None, cue, frames)
        (folder / "review.json").write_text(json.dumps(feedback, indent=2))
        if feedback["accepted"]:
            break
        exposure = max(-2, min(2, exposure + float(feedback["exposure_delta"])))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("soundtrack", type=Path, help="Short WAV cue (2 seconds or longer)")
    parser.add_argument("directory", type=Path, help="Fresh output directory")
    parser.add_argument("--passes", type=int, choices=range(1, 5), default=2)
    parser.add_argument("--hosted-video", action="store_true", help="Use a compatible hosted video ID and server-side video_read")
    args = parser.parse_args()
    render_loop(client(), args.directory, args.soundtrack, args.passes, hosted=args.hosted_video)
