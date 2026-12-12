import os

from openai import OpenAI

MODEL = "gpt-6.3-astra"


def client():
    return OpenAI(api_key=os.environ["BEATAPI_API_KEY"], base_url="https://api.beatapi.io/v1",
                  max_retries=0, timeout=90)


def chat(api, prompt):
    reply = api.chat.completions.create(model=MODEL, messages=[{"role": "user", "content": prompt}])
    return reply.choices[0].message.content


def respond(api, prompt):
    tool = {"type": "function", "name": "scene_fps", "description": "Read the scene frame rate.",
            "parameters": {"type": "object", "properties": {}, "required": [], "additionalProperties": False},
            "strict": True}
    history = [{"role": "user", "content": prompt}]
    first = api.responses.create(model=MODEL, input=history, tools=[tool],
                                 tool_choice={"type": "function", "name": "scene_fps"},
                                 reasoning={"effort": "medium"}, store=False,
                                 include=["reasoning.encrypted_content"])
    history.extend(item.model_dump(exclude_none=True) for item in first.output)
    calls = [item for item in first.output if item.type == "function_call"]
    if not calls:
        return first.output_text
    for item in calls:
        if item.name != "scene_fps":
            raise ValueError("Unexpected tool")
        history.append({"type": "function_call_output", "call_id": item.call_id, "output": "24"})
    return api.responses.create(model=MODEL, input=history, tools=[tool], store=False).output_text


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=["respond", "chat"])
    parser.add_argument("prompt")
    args = parser.parse_args()
    print({"respond": respond, "chat": chat}[args.mode](client(), args.prompt))
