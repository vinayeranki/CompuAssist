import speech_recognition as sr
import webbrowser
import pyttsx3
import musicLibrary
import requests
from openai import OpenAI
from gtts import gTTS
import pygame
import os
import wikipedia

# Initialize recognizer and speech engines
recognizer = sr.Recognizer()
engine = pyttsx3.init()

# API Keys (load from environment variables in real use)
newsapi = "<Your NewsAPI Key Here>"
weatherapi = "<Your OpenWeatherMap Key Here>"

def speak_old(text):
    """Fallback text-to-speech (offline)."""
    engine.say(text)
    engine.runAndWait()

def speak(text):
    """Text-to-speech with gTTS + pygame."""
    try:
        tts = gTTS(text)
        tts.save("temp.mp3")
        pygame.mixer.init()
        pygame.mixer.music.load("temp.mp3")
        pygame.mixer.music.play()

        while pygame.mixer.music.get_busy():
            pygame.time.Clock().tick(10)

        pygame.mixer.music.unload()
        os.remove("temp.mp3")
    except:
        # If gTTS fails, fallback to pyttsx3
        speak_old(text)

def aiProcess(command):
    """Handle AI-based responses using OpenAI API."""
    client = OpenAI(api_key="<Your OpenAI API Key Here>")

    completion = client.chat.completions.create(
        model="gpt-3.5-turbo",
        messages=[
            {"role": "system", "content": "You are CompuAssist, a helpful AI assistant. Keep responses short."},
            {"role": "user", "content": command}
        ]
    )

    return completion.choices[0].message.content

def get_weather(city):
    """Fetch weather info using OpenWeatherMap API."""
    url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={weatherapi}&units=metric"
    r = requests.get(url)
    if r.status_code == 200:
        data = r.json()
        temp = data["main"]["temp"]
        desc = data["weather"][0]["description"]
        return f"The temperature in {city} is {temp}°C with {desc}."
    else:
        return "Sorry, I could not fetch the weather."

def processCommand(c):
    """Process spoken command."""
    c = c.lower()
    if "open google" in c:
        webbrowser.open("https://google.com")
    elif "open facebook" in c:
        webbrowser.open("https://facebook.com")
    elif "open youtube" in c:
        webbrowser.open("https://youtube.com")
    elif "open linkedin" in c:
        webbrowser.open("https://linkedin.com")
    elif c.startswith("play"):
        song = c.split(" ")[1]
        link = musicLibrary.music.get(song)
        if link:
            webbrowser.open(link)
        else:
            speak("Sorry, I couldn't find that song.")
    elif "news" in c:
        r = requests.get(f"https://newsapi.org/v2/top-headlines?country=in&apiKey={newsapi}")
        if r.status_code == 200:
            articles = r.json().get("articles", [])
            for article in articles[:5]:  # limit to 5 headlines
                speak(article["title"])
        else:
            speak("Sorry, I couldn't fetch news right now.")
    elif "weather" in c:
        try:
            city = c.split("in")[-1].strip()
            weather_report = get_weather(city)
            speak(weather_report)
        except:
            speak("Please say the city name after 'weather in ...'")
    elif "wikipedia" in c:
        try:
            topic = c.replace("wikipedia", "").strip()
            summary = wikipedia.summary(topic, sentences=2)
            speak(summary)
        except:
            speak("Sorry, I couldn't fetch that from Wikipedia.")
    else:
        # Let AI handle other queries
        output = aiProcess(c)
        speak(output)

if __name__ == "__main__":
    speak("Initializing CompuAssist....")
    while True:
        r = sr.Recognizer()
        print("recognizing...")
        try:
            with sr.Microphone() as source:
                print("Listening...")
                audio = r.listen(source, timeout=2, phrase_time_limit=1)
            word = r.recognize_google(audio)
            if word.lower() == "compuassist":
                speak("Yes")
                with sr.Microphone() as source:
                    print("CompuAssist Active...")
                    audio = r.listen(source)
                    command = r.recognize_google(audio)
                    processCommand(command)
        except Exception as e:
            print("Error; {0}".format(e))
