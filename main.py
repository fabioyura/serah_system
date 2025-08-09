# arquivo testando api gpt
import os
from dotenv import load_dotenv
from openai import OpenAI

# Carrega variáveis do .env
load_dotenv()

client = OpenAI(
    base_url="https://router.huggingface.co/v1",
    api_key=os.getenv("HF_API_KEY"),
)

completion = client.chat.completions.create(
    model="openai/gpt-oss-20b:novita",
    messages=[
        {"role": "user", "content": "What is the capital of France?"}
    ],
)

print(completion.choices[0].message)
