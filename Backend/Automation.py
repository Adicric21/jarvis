
from AppOpener import close, open as appopen
from webbrowser import open as webopen
from pywhatkit import search, playonyt
from dotenv import dotenv_values
from bs4 import BeautifulSoup
from rich import print
from groq import Groq
import webbrowser
import subprocess
import requests
import keyboard
import asyncio
import os
import platform

# Load API key
env_vars = dotenv_values(".env")
GroqAPIKey = env_vars.get("GroqAPIKey")

client = None
if GroqAPIKey:
    client = Groq(api_key=GroqAPIKey)

messages = []

SystemChatBot = [
    {
        "role": "system",
        "content": "You are a professional content writer. Write applications, essays, codes, letters, notes, poems etc."
    }
]


# ---------------- GOOGLE SEARCH ----------------
def GoogleSearch(topic):
    search(topic)
    return True


# ---------------- YOUTUBE SEARCH ----------------
def YouTubeSearch(topic):
    url = f"https://www.youtube.com/results?search_query={topic}"
    webbrowser.open(url)
    return True


# ---------------- PLAY YOUTUBE ----------------
def PlayYoutube(query):
    try:
        playonyt(query)
        return True
    except Exception as e:
        print(e)
        return False


# ---------------- CONTENT GENERATION ----------------
def Content(topic):

    if not client:
        print("Groq API key missing")
        return False

    try:

        messages.append({"role": "user", "content": topic})

        completion = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=SystemChatBot + messages,
            temperature=0.7,
            max_tokens=1500
        )

        answer = completion.choices[0].message.content

        os.makedirs("Data", exist_ok=True)

        filename = topic.replace(" ", "_") + ".txt"
        filepath = os.path.join("Data", filename)

        with open(filepath, "w", encoding="utf-8") as f:
            f.write(answer)

        subprocess.Popen(["notepad.exe", filepath])

        return True

    except Exception as e:
        print("Content error:", e)
        return False


# ---------------- OPEN APP ----------------
def OpenApp(app):

    try:
        appopen(app, match_closest=True)
        return True

    except:

        try:
            url = f"https://www.google.com/search?q={app}"
            webbrowser.open(url)
            return True
        except:
            return False


# ---------------- CLOSE APP ----------------
def CloseApp(app):

    try:
        close(app, match_closest=True)
        return True
    except:
        return False


# ---------------- SYSTEM COMMANDS ----------------
def System(command):

    try:

        if command == "mute":
            keyboard.press_and_release("volume mute")

        elif command == "unmute":
            keyboard.press_and_release("volume mute")

        elif command == "volume up":
            keyboard.press_and_release("volume up")

        elif command == "volume down":
            keyboard.press_and_release("volume down")

        return True

    except:
        return False


# ---------------- COMMAND EXECUTION ----------------
async def TranslateAndExecute(commands):

    tasks = []

    for command in commands:

        print("Executing:", command)

        if command.startswith("open "):
            app = command.replace("open ", "")
            tasks.append(asyncio.to_thread(OpenApp, app))

        elif command.startswith("close "):
            app = command.replace("close ", "")
            tasks.append(asyncio.to_thread(CloseApp, app))

        elif command.startswith("play "):
            song = command.replace("play ", "")
            tasks.append(asyncio.to_thread(PlayYoutube, song))

        elif command.startswith("content "):
            topic = command.replace("content ", "")
            tasks.append(asyncio.to_thread(Content, topic))

        elif command.startswith("google search "):
            topic = command.replace("google search ", "")
            tasks.append(asyncio.to_thread(GoogleSearch, topic))

        elif command.startswith("youtube search "):
            topic = command.replace("youtube search ", "")
            tasks.append(asyncio.to_thread(YouTubeSearch, topic))

        elif command.startswith("system "):
            cmd = command.replace("system ", "")
            tasks.append(asyncio.to_thread(System, cmd))

        else:
            print("Unknown command:", command)

    if tasks:
        await asyncio.gather(*tasks)


# ---------------- MAIN AUTOMATION ----------------
async def Automation(commands):

    print("Commands received:", commands)

    await TranslateAndExecute(commands)

    print("Automation Finished")

    return True
