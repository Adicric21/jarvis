import pygame
import random
import asyncio
import edge_tts
import os
from dotenv import dotenv_values

# Load voice
env_vars = dotenv_values(".env")
AssistantVoice = env_vars.get("AssistantVoice", "en-US-AriaNeural")

os.makedirs("Data", exist_ok=True)

AUDIO_FILE = os.path.join("Data", "speech.mp3")


async def TextToAudioFile(text):

    if os.path.exists(AUDIO_FILE):
        os.remove(AUDIO_FILE)

    communicate = edge_tts.Communicate(
        text,
        AssistantVoice,
        pitch="+5Hz",
        rate="+10%"
    )

    await communicate.save(AUDIO_FILE)


def TTS(text, func=lambda r=None: True):

    try:

        asyncio.run(TextToAudioFile(text))

        if not pygame.mixer.get_init():
            pygame.mixer.init()

        pygame.mixer.music.load(AUDIO_FILE)
        pygame.mixer.music.play()

        clock = pygame.time.Clock()

        while pygame.mixer.music.get_busy():

            if not func():
                break

            clock.tick(10)

        return True

    except Exception as e:

        print("TTS Error:", e)
        return False

    finally:

        try:
            pygame.mixer.music.stop()
        except:
            pass


def TextToSpeech(text, func=lambda r=None: True):

    sentences = text.split(".")

    responses = [
        "The rest of the result is displayed on the screen.",
        "Please check the chat screen for the remaining information.",
        "The rest of the answer has been printed on the screen.",
        "More information is available on the chat screen.",
        "Kindly check the screen for the remaining details."
    ]

    if len(sentences) > 4 and len(text) > 250:

        short_text = " ".join(sentences[:2]) + ". " + random.choice(responses)

        TTS(short_text, func)

    else:

        TTS(text, func)


if __name__ == "__main__":

    while True:

        Text = input("Enter text: ")

        TextToSpeech(Text)
