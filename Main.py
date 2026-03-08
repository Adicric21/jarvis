from Frontend.GUI import (
    GraphicalUserInterface,
    SetAsssistantStatus,
    ShowTextToScreen,
    TempDirectoryPath,
    SetMicrophoneStatus,
    AnswerModifier,
    QueryModifier,
    GetMicrophoneStatus,
    GetAssistantStatus,
)

from Backend.Model import FirstLayerDMM
from Backend.RealtimeSearchEngine import RealtimeSearchEngine
from Backend.Automation import Automation
from Backend.SpeechToText import SpeechRecognition
from Backend.Chatbot import ChatBot
from Backend.TextToSpeech import TextToSpeech

from dotenv import dotenv_values
from asyncio import run
from time import sleep
import threading
import json
import os
import subprocess


env_vars = dotenv_values(".env")

Username = env_vars.get("Username","User")
Assistantname = env_vars.get("Assistantname","Assistant")

functions = [
    "open",
    "close",
    "play",
    "system",
    "content",
    "google search",
    "youtube search"
]


# ---------------- INITIAL SETUP ----------------

def InitialExecution():

    os.makedirs("Data",exist_ok=True)

    if not os.path.exists("Data/ChatLog.json"):
        with open("Data/ChatLog.json","w") as f:
            f.write("[]")

    SetMicrophoneStatus("False")

    ShowTextToScreen("")

    SetAsssistantStatus("Available...")


# ---------------- MAIN EXECUTION ----------------

def MainExecution():

    try:

        SetAsssistantStatus("Listening...")

        Query = SpeechRecognition()

        if not Query:
            return

        ShowTextToScreen(f"{Username}: {Query}")

        SetAsssistantStatus("Thinking...")

        Decision = FirstLayerDMM(Query)

        print("Decision:",Decision)

        # ---------------- TASK EXECUTION ----------------

        for cmd in Decision:

            if any(cmd.startswith(func) for func in functions):

                SetAsssistantStatus("Executing...")

                run(Automation([cmd]))

                SetMicrophoneStatus("False")

                return


        # ---------------- IMAGE GENERATION ----------------

        for cmd in Decision:

            if cmd.startswith("generate image"):

                prompt = cmd.replace("generate image","").strip()

                with open("Frontend/Files/ImageGeneration.data","w") as f:
                    f.write(f"{prompt},True")

                subprocess.Popen(["python","Backend/ImageGeneration.py"])

                SetMicrophoneStatus("False")

                return


        # ---------------- GENERAL CHAT ----------------

        for cmd in Decision:

            if cmd.startswith("general"):

                query = cmd.replace("general","").strip()

                Answer = ChatBot(QueryModifier(query))

                ShowTextToScreen(f"{Assistantname}: {Answer}")

                SetAsssistantStatus("Answering...")

                TextToSpeech(Answer)

                SetMicrophoneStatus("False")

                return


        # ---------------- REALTIME SEARCH ----------------

        for cmd in Decision:

            if cmd.startswith("realtime"):

                query = cmd.replace("realtime","").strip()

                SetAsssistantStatus("Searching...")

                Answer = RealtimeSearchEngine(QueryModifier(query))

                ShowTextToScreen(f"{Assistantname}: {Answer}")

                SetAsssistantStatus("Answering...")

                TextToSpeech(Answer)

                SetMicrophoneStatus("False")

                return


        # ---------------- EXIT ----------------

        if "exit" in Decision:

            TextToSpeech("Goodbye")

            os._exit(0)

    except Exception as e:

        print("MainExecution Error:",e)

        SetMicrophoneStatus("False")


# ---------------- BACKGROUND LOOP ----------------

def FirstThread():

    while True:

        try:

            MicStatus = GetMicrophoneStatus().lower()

            if MicStatus == "true":

                print("Mic Activated")

                MainExecution()

                sleep(1)

            else:

                if "Available" not in GetAssistantStatus():

                    SetAsssistantStatus("Available...")

                sleep(0.3)

        except Exception as e:

            print("Thread Error:",e)

            sleep(1)


# ---------------- GUI THREAD ----------------

def SecondThread():

    GraphicalUserInterface()


# ---------------- ENTRY POINT ----------------

if __name__ == "__main__":

    InitialExecution()

    thread = threading.Thread(target=FirstThread,daemon=True)

    thread.start()

    SecondThread()