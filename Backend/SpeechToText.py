
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
from dotenv import dotenv_values
import os
import time
import mtranslate as mt

# Load language
env_vars = dotenv_values(".env")
InputLanguage = env_vars.get("InputLanguage", "en")

# HTML page for speech recognition
HtmlCode = """
<!DOCTYPE html>
<html>
<body>

<button id="start" onclick="startRecognition()">Start</button>
<button id="end" onclick="stopRecognition()">Stop</button>

<p id="output"></p>

<script>
let recognition;
const output = document.getElementById("output");

function startRecognition(){
    recognition = new (window.SpeechRecognition || window.webkitSpeechRecognition)();
    recognition.lang = '';
    recognition.continuous = true;

    recognition.onresult = function(event){
        const transcript = event.results[event.results.length - 1][0].transcript;
        output.textContent = transcript;
    };

    recognition.start();
}

function stopRecognition(){
    recognition.stop();
}
</script>

</body>
</html>
"""

HtmlCode = HtmlCode.replace("recognition.lang = '';", f"recognition.lang = '{InputLanguage}';")

# Create folders
os.makedirs("Data", exist_ok=True)

# Save html
with open("Data/Voice.html", "w", encoding="utf-8") as f:
    f.write(HtmlCode)

# Browser setup
chrome_options = Options()
chrome_options.add_argument("--use-fake-ui-for-media-stream")
chrome_options.add_argument("--disable-infobars")

driver = webdriver.Chrome(
    service=Service(ChromeDriverManager().install()),
    options=chrome_options
)

# Open recognition page once
driver.get("file:///" + os.path.abspath("Data/Voice.html"))

TempDirPath = os.path.join(os.getcwd(), "Frontend", "Files")
os.makedirs(TempDirPath, exist_ok=True)


def SetAssistantStatus(Status):
    with open(os.path.join(TempDirPath, "Status.data"), "w", encoding="utf-8") as file:
        file.write(Status)


def QueryModifier(Query):

    Query = Query.lower().strip()

    question_words = ["how","what","who","where","when","why","which","whose","whom","can you"]

    if any(word in Query for word in question_words):
        if not Query.endswith("?"):
            Query += "?"
    else:
        if not Query.endswith("."):
            Query += "."

    return Query.capitalize()


def UniversalTranslator(Text):
    return mt.translate(Text, "en", "auto")


def SpeechRecognition():

    driver.find_element(By.ID, "start").click()

    while True:
        try:

            Text = driver.find_element(By.ID, "output").text

            if Text:

                driver.find_element(By.ID, "end").click()

                if InputLanguage.lower().startswith("en"):
                    return QueryModifier(Text)

                else:
                    SetAssistantStatus("Translating...")
                    return QueryModifier(UniversalTranslator(Text))

            time.sleep(0.3)

        except Exception:
            time.sleep(0.3)


if __name__ == "__main__":

    while True:

        query = SpeechRecognition()

        print("Recognized:", query)
