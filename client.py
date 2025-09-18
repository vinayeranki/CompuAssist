from openai import OpenAI

# Quick test for OpenAI
client = OpenAI(
  api_key="<Your OpenAI API Key Here>",
)

completion = client.chat.completions.create(
  model="gpt-3.5-turbo",
  messages=[
    {"role": "system", "content": "You are CompuAssist, a helpful AI assistant."},
    {"role": "user", "content": "What is coding?"}
  ]
)

print(completion.choices[0].message.content)
