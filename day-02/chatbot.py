import os
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()
client = genai.Client()

config = types.GenerateContentConfig(
    system_instruction="You are a concise, helpful CloudSwift assistant. Keep answers brief and clear.",
    temperature=0.7,
    thinking_config=types.ThinkingConfig(
        thinking_level="LOW"
    )
)

chat = client.chats.create(
    model="gemini-3.6-flash",
    config=config
)

print("CloudSwift Assistant initialized! Type 'exit' or 'quit' to end the chat.\n")

while True:
    user_input = input("You: ").strip()
    if user_input.lower() in ["exit", "quit"]:
        print("Goodbye!")
        break
    if not user_input:
        continue

    try:
        response = chat.send_message(user_input)
        print(f"Assistant: {response.text}\n")
    except Exception as e:
        print(f"Error: {e}\n")
