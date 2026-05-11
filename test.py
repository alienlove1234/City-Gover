from openai import OpenAI
client = OpenAI(api_key="sk-ac2e59dbf59d4084902068ff7042b8b0", base_url="https://api.deepseek.com")
completion = client.chat.completions.create(
    model="deepseek-v4-pro",
    messages=[{"role": "user", "content": "hi"}]
)
print(completion.choices[0].message.content)