import os
from openai import OpenAI

client = OpenAI(api_key=os.environ["BEATAPI_API_KEY"], base_url="https://api.beatapi.io/v1")
print(client.responses.create(model="gpt-6.3-astra", input="Explain a Blender area light.").output_text)
