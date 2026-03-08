
from groq import Groq
from dotenv import dotenv_values
from json import load, dump
import os
import datetime

env_vars = dotenv_values(".env")

Username = env_vars.get("Username", "User")
Assistantname = env_vars.get("Assistantname", "Assistant")
GroqAPIKey = env_vars.get("GroqAPIKey")

client = Groq(api_key=GroqAPIKey)

# system prompt
System = f"""
You are {Assistantname}, an intelligent AI assistant helping {Username}.

Give short clear answers.
Always reply in English.
"""

SystemChatBot = [
    {"role": "system", "content": System}
]

os.makedirs("Data", exist_ok=True)

if not os.path.exists("Data/ChatLog.json"):
    with open("Data/ChatLog.json", "w") as f:
        f.write("[]")


def RealtimeInformation():

    now = datetime.datetime.now()

    return f"""
Current date: {now.strftime("%d %B %Y")}
Current time: {now.strftime("%H:%M")}
"""


def ChatBot(Query):

    try:

        with open("Data/ChatLog.json", "r") as f:
            messages = load(f)

        messages.append({"role": "user", "content": Query})

        completion = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=SystemChatBot + [{"role": "system", "content": RealtimeInformation()}] + messages,
            temperature=0.7,
            max_tokens=1024
        )

        Answer = completion.choices[0].message.content

        messages.append({"role": "assistant", "content": Answer})

        with open("Data/ChatLog.json", "w") as f:
            dump(messages, f, indent=4)

        return Answer

    except Exception as e:

        print("Chatbot Error:", e)

        return "Sorry, I am having trouble connecting to my brain."   

