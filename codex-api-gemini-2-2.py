import os
import pyttsx3
import speech_recognition as sr
import requests
import json
import subprocess
import warnings
import time

# === API Configuration ===
API_KEY = "AIzaSyD56QIgr9Gi4bMBXGlJfgHkTiMO-mzqInQ"
GEMINI_URL = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key={API_KEY}"
exit_keywords = ["exit", "quit", "stop", "cancel", "disconnect", "close", "no", "done"]

# === Voice Setup ===
warnings.filterwarnings("ignore", category=UserWarning, module='comtypes')
engine = pyttsx3.init()
voices = engine.getProperty('voices')
for voice in voices:
    if "zira" in voice.name.lower():
        engine.setProperty('voice', voice.id)
        break
else:
    engine.setProperty('voice', voices[0].id)

def speak(text):
    print("🤖:", text)
    engine.say(text)
    engine.runAndWait()
    time.sleep(0.1)

# === Reliable Listening Function ===
def listen(prompt_text=None, allow_exit=True):
    try:
        if prompt_text:
            speak(prompt_text)

        recognizer = sr.Recognizer()
        with sr.Microphone() as source:
            recognizer.adjust_for_ambient_noise(source, duration=0.3)
            print("🎙 Listening...")
            audio = recognizer.listen(source, timeout=6, phrase_time_limit=5)

        print("🎧 Recognizing...")
        text = recognizer.recognize_google(audio).lower().strip()
        print("✅ You said:", text)

        if allow_exit and any(word == text for word in exit_keywords):
            speak("Okay, ending the session.")
            exit()

        return text

    except sr.WaitTimeoutError:
        speak("No response detected.")
    except sr.UnknownValueError:
        speak("Sorry, I didn’t catch that.")
    except Exception as e:
        print("Listening error:", e)
        speak("Something went wrong while listening.")
    return ""

# === Fallback for Known Commands ===
def fallback_command(user_request):
    known_apps = {
        # 👨‍💻 Development Tools
        "visual studio professional": "winget install Microsoft.VisualStudio.2022.Professional",
        "visual studio community": "winget install Microsoft.VisualStudio.2022.Community",
        "vs code": "winget install Microsoft.VisualStudioCode",
        "pycharm community": "winget install JetBrains.PyCharm.Community",
        "pycharm professional": "winget install JetBrains.PyCharm.Professional",
        "intellij idea community": "winget install JetBrains.IntelliJIDEA.Community",
        "intellij idea ultimate": "winget install JetBrains.IntelliJIDEA.Ultimate",
        "android studio": "winget install Google.AndroidStudio",
        "netbeans": "winget install Apache.NetBeans",
        "node.js lts": "winget install OpenJS.NodeJS.LTS",
        "python": "winget install Python.Python.3",
        "git": "winget install Git.Git",
        "github desktop": "winget install GitHub.GitHubDesktop",
        "docker desktop": "winget install Docker.DockerDesktop",
        "postman": "winget install Postman.Postman",
        "xamp": "winget install Bitnami.XAMPP",
        "mongodb compass": "winget install MongoDB.Compass.Full",
        "mysql workbench": "winget install Oracle.MySQLWorkbench",

        # 🌐 Browsers
        "chrome": "winget install Google.Chrome",
        "firefox": "winget install Mozilla.Firefox",
        "brave": "winget install Brave.Brave",
        "opera": "winget install Opera.Opera",
        "edge": "winget install Microsoft.Edge",

        # 📝 Editors
        "notepad++": "winget install Notepad++.Notepad++",
        "sublime text": "winget install SublimeHQ.SublimeText.4",
        "atom": "winget install GitHub.Atom",

        # 🎥 Media
        "vlc": "winget install VideoLAN.VLC",
        "spotify": "winget install Spotify.Spotify",
        "obs studio": "winget install OBSProject.OBSStudio",
        "audacity": "winget install Audacity.Audacity",

        # 📦 Compression & Utilities
        "7zip": "winget install 7zip.7zip",
        "winrar": "winget install RARLab.WinRAR",
        "everything search": "winget install Voidtools.Everything",
        "powertoys": "winget install Microsoft.PowerToys",

        # 💬 Communication
        "discord": "winget install Discord.Discord",
        "zoom": "winget install Zoom.Zoom",
        "skype": "winget install Microsoft.Skype",
        "telegram": "winget install Telegram.TelegramDesktop",
        "microsoft teams": "winget install Microsoft.Teams",

        # ☁️ Cloud & Sync
        "dropbox": "winget install Dropbox.Dropbox",
        "onedrive": "winget install Microsoft.OneDrive",
        "google drive": "winget install Google.Drive",

        # 📸 Screenshot & Graphics
        "sharex": "winget install ShareX.ShareX",
        "gimp": "winget install GIMP.GIMP",
        "paint.net": "winget install dotPDNLLC.paintdotnet",

        # 🔒 Security
        "bitwarden": "winget install Bitwarden.Bitwarden",
        "malwarebytes": "winget install Malwarebytes.Malwarebytes",

        # 🧪 Testing Tools
        "fiddler": "winget install Progress.Fiddler",
        "wireshark": "winget install WiresharkFoundation.Wireshark",

        # 🧹 System Tools
        "ccleaner": "winget install Piriform.CCleaner",
        "rufus": "winget install Rufus.Rufus",
        "virtualbox": "winget install Oracle.VirtualBox",
        "vmware workstation player": "winget install VMware.WorkstationPlayer",

        # 🌙 Eclipse IDEs & Related Tools
        "eclipse ide for java developers": "winget install --id EclipseFoundation.EclipseIDEforJavaDevelopers",
        "eclipse theia ide": "winget install --id EclipseFoundation.TheiaIDE",
        "eclipse theia blueprint": "winget install --id EclipseFoundation.TheiaBlueprint",
        "eclipse mosquitto": "winget install --id EclipseFoundation.Mosquitto",
        "eclipse sumo": "winget install --id EclipseFoundation.SUMO",
        "eclipse clp 7.0": "winget install --id Coninfer.ECLiPSeCLP.7.0",
        "eclipse clp 7.1": "winget install --id Coninfer.ECLiPSeCLP.7.1",

        # ☕ Eclipse Temurin JDKs
        "temurin jdk 8": "winget install --id EclipseAdoptium.Temurin.8.JDK",
        "temurin jdk 11": "winget install --id EclipseAdoptium.Temurin.11.JDK",
        "temurin jdk 17": "winget install --id EclipseAdoptium.Temurin.17.JDK",
        "temurin jdk 21": "winget install --id EclipseAdoptium.Temurin.21.JDK",
        "temurin jdk 22": "winget install --id EclipseAdoptium.Temurin.22.JDK",
        "temurin jdk 23": "winget install --id EclipseAdoptium.Temurin.23.JDK",
        "temurin jdk 24": "winget install --id EclipseAdoptium.Temurin.24.JDK"
    }

    for key, cmd in known_apps.items():
        if key in user_request:
            return cmd
    return None

# === Get Install Command via Gemini or Fallback ===
def get_command_from_ai(user_request):
    fallback = fallback_command(user_request)
    if fallback:
        return fallback

    speak("Let me check that for you...")
    headers = {"Content-Type": "application/json"}
    data = {
        "contents": [
            {
                "parts": [
                    {
                        "text": (
                            f"Only return a valid Windows winget install command using a real package ID. "
                            f"Make sure it exists in the official winget repository. Do not guess. "
                            f"Do not include explanations. Just the command.\nInput: {user_request}"
                        )
                    }
                ]
            }
        ]
    }

    print("🤖: Asking Gemini...")
    response = requests.post(GEMINI_URL, headers=headers, data=json.dumps(data))
    if response.status_code == 200:
        reply = response.json()
        full_text = reply['candidates'][0]['content']['parts'][0]['text'].strip()
        for line in full_text.splitlines():
            if line.lower().startswith("winget"):
                return line.strip()
    else:
        speak("Gemini failed to respond.")
        print("Gemini error:", response.status_code, response.text)
    return None

# === Validate winget command before running ===
def validate_winget_command(command):
    try:
        package_id = command.split()[-1]
        result = subprocess.run(["winget", "search", package_id], capture_output=True, text=True)
        if "No package found" not in result.stdout:
            return True
        else:
            print("❌ Package not found:", package_id)
            return False
    except Exception as e:
        print("Winget validation error:", e)
        return False

# === Search in Winget ===
def search_winget(app_name):
    try:
        result = subprocess.run(["winget", "search", app_name], capture_output=True, text=True)
        if result.returncode == 0 and "No package found" not in result.stdout:
            print(result.stdout)
            speak("Found results. Check your terminal.")
        else:
            speak("Nothing found in winget search.")
    except Exception as e:
        speak("There was a problem searching.")
        print("Search error:", e)

# === Run CMD Command ===
def launch_cmd(command):
    os.system(f'start cmd /k "{command} && pause"')

# === Main Assistant Loop ===
def run_installer():
    while True:
        user_input = listen("Which software would you like to install?")
        if not user_input:
            continue

        ai_command = get_command_from_ai(user_input)
        if ai_command:
            confirmation = listen("Should I install it? Say yes to continue.", allow_exit=False)
            if "yes" not in confirmation:
                confirmation = listen("Just confirming again — should I install it?", allow_exit=False)

            if "yes" in confirmation:
                speak("Verifying the package...")
                if validate_winget_command(ai_command):
                    speak("Package verified. Installing now.")
                    launch_cmd(ai_command)
                else:
                    speak("That package doesn’t seem valid. Skipping it.")
            else:
                speak("Okay, skipping that.")
        else:
            speak("I couldn't get the install command. Trying winget search...")
            search_winget(user_input)

        again = listen("Would you like to install anything else?")
        if not again or any(word == again for word in exit_keywords):
            speak("Alright. Goodbye!")
            break

# === Start the Assistant ===
run_installer()
