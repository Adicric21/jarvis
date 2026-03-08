
import cohere
from dotenv import dotenv_values

env_vars = dotenv_values(".env")
CohereAPIKey = env_vars.get("CohereAPIKey")

co = cohere.Client(CohereAPIKey)

# Supported commands
funcs = [
    "exit",
    "general",
    "realtime",
    "open",
    "close",
    "play",
    "generate image",
    "system",
    "content",
    "google search",
    "youtube search",
    "reminder"
]

preamble = """
You are a decision classification model.

Your job is ONLY to classify the user request.

Allowed outputs examples:

general who is akbar
realtime news about india
open youtube
close chrome
play let her go
generate image lion in jungle
system mute
content write leave application
google search python tutorial
youtube search machine learning
reminder 10pm meeting
exit

Never answer the question.
Only return the classified command.
"""

ChatHistory = [
    {"role": "USER", "message": "open youtube"},
    {"role": "CHATBOT", "message": "open youtube"},
    {"role": "USER", "message": "who is akbar"},
    {"role": "CHATBOT", "message": "general who is akbar"},
]


def FirstLayerDMM(prompt: str):

    try:

        response = co.chat(
            model="command-r",   # FIXED MODEL
            message=prompt,
            temperature=0.2,
            chat_history=ChatHistory,
            preamble=preamble
        )

        text = response.text.strip().lower()

        tasks = [t.strip() for t in text.split(",")]

        valid_tasks = []

        for task in tasks:
            for func in funcs:
                if task.startswith(func):
                    valid_tasks.append(task)

        if not valid_tasks:
            valid_tasks.append(f"general {prompt}")

        return valid_tasks

    except Exception as e:
        print("Model Error:", e)
        return [f"general {prompt}"]


if __name__ == "__main__":

    while True:

        user = input(">>> ")

        if user.lower() in ["exit", "quit"]:
            break

        result = FirstLayerDMM(user)

        print(result)
