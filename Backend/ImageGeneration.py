
import asyncio
from random import randint
from PIL import Image
import requests
from dotenv import get_key
import os
from time import sleep

# HuggingFace Stable Diffusion API
API_URL = "https://api-inference.huggingface.co/models/stabilityai/stable-diffusion-xl-base-1.0"
headers = {"Authorization": f"Bearer {get_key('.env', 'HuggingFaceAPIKey')}"}

# Ensure Data folder exists
os.makedirs("Data", exist_ok=True)


def open_images(prompt):
    folder = "Data"
    prompt = prompt.replace(" ", "_")

    for i in range(1, 5):

        path = os.path.join(folder, f"{prompt}{i}.jpg")

        try:
            img = Image.open(path)
            img.show()
            sleep(1)

        except:
            print("Image not found:", path)


async def query(payload):

    try:

        response = await asyncio.to_thread(
            requests.post,
            API_URL,
            headers=headers,
            json=payload
        )

        response.raise_for_status()

        return response.content

    except Exception as e:

        print("API Error:", e)
        return None


async def generate_images(prompt):

    tasks = []

    for i in range(4):

        seed = randint(0, 1000000)

        payload = {
            "inputs": f"{prompt}, ultra realistic, 4k, high quality, seed={seed}"
        }

        tasks.append(asyncio.create_task(query(payload)))

    results = await asyncio.gather(*tasks)

    prompt = prompt.replace(" ", "_")

    for i, image in enumerate(results):

        if image:

            path = f"Data/{prompt}{i+1}.jpg"

            with open(path, "wb") as f:
                f.write(image)


def GenerateImages(prompt):

    asyncio.run(generate_images(prompt))
    open_images(prompt)


# ---------------- WATCH FILE ----------------
while True:

    try:

        with open("Frontend/Files/ImageGeneration.data", "r") as f:
            data = f.read()

        prompt, status = data.split(",")

        if status.strip().lower() == "true":

            print("Generating Images...")

            GenerateImages(prompt)

            with open("Frontend/Files/ImageGeneration.data", "w") as f:
                f.write("False,False")

            break

        else:
            sleep(1)

    except:
        sleep(1)

