"""Iterate a shot brief with an absolute deadline and a resumable local checkpoint."""
import argparse
import fcntl
import json
import signal
from contextlib import contextmanager
import time
from pathlib import Path

from .client import MODEL, client


@contextmanager
def time_limit(seconds):
    """Interrupt a stalled SDK call when the remaining wall-clock budget expires."""
    def expired(signum, frame):
        raise TimeoutError("Checkpoint wall-clock limit reached")
    previous = signal.signal(signal.SIGALRM, expired)
    signal.setitimer(signal.ITIMER_REAL, seconds)
    try:
        yield
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, previous)


def revise(api, task, draft, timeout):
    result = api.with_options(timeout=timeout).responses.create(
        model=MODEL, instructions="Improve this shot brief. Return JSON with draft (text), "
        "done (boolean), and evidence (text describing which criteria the draft satisfies).",
        input=json.dumps({"criteria": task, "previous_draft": draft}),
        text={"format": {"type": "json_object"}}, max_output_tokens=2000)
    report = json.loads(result.output_text)
    if (not isinstance(report["done"], bool) or not isinstance(report["draft"], str)
            or not report["draft"].strip() or not isinstance(report["evidence"], str)):
        raise ValueError("Invalid checkpoint response")
    return report


def iterate(task, path, hours, interval, limit, step, now=time.time, pause=time.sleep):
    if not task.strip() or not 0 < hours <= 24 or interval <= 0 or limit < 1:
        raise ValueError("Provide criteria, a positive budget up to 24h, interval and step cap")
    path = Path(path)
    with path.with_suffix(path.suffix + ".lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        state = (json.loads(path.read_text()) if path.exists() else
                 {"task": task, "deadline": now() + hours * 3600, "count": 0,
                  "draft": "", "done": False, "next_at": now()})
        if state["task"] != task:
            raise ValueError("Use a different checkpoint for this task")
        def save():
            temp = path.with_suffix(path.suffix + ".tmp")
            temp.write_text(json.dumps(state, indent=2))
            temp.replace(path)
        save()
        while not state["done"] and state["count"] < limit:
            remaining = state["deadline"] - now()
            if remaining <= 0:
                break
            wait = state["next_at"] - now()
            if wait > 0:
                pause(min(wait, remaining))
                continue
            timeout = min(90, remaining)
            with time_limit(timeout):
                report = step(task, state["draft"], timeout)
            state.update(draft=report["draft"], evidence=report["evidence"],
                         done=report["done"] and bool(report["evidence"].strip()),
                         count=state["count"] + 1, next_at=now() + interval)
            save()
        return state


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("task")
    parser.add_argument("--hours", default=4, type=float)
    parser.add_argument("--interval", default=1800, type=int)
    parser.add_argument("--limit", default=48, type=int)
    parser.add_argument("--checkpoint", default="checkpoint.json")
    args = parser.parse_args()
    api = client()
    print(iterate(args.task, args.checkpoint, args.hours, args.interval, args.limit,
                  lambda task, draft, timeout: revise(api, task, draft, timeout)))
