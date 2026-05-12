import pyttsx3
import datetime
from flask import Flask, app, jsonify, request, render_template
import os
import webbrowser
import speech_recognition as sr
import cv2  
import smtplib
import time
import random
import requests
import wikipedia
import pywhatkit as kit
import openai
import json
from dotenv import load_dotenv
load_dotenv()


engine = pyttsx3.init()

class VirtualAssistant:
    def _init_(self):
        self.name = "JARVIS"
        self.user_name = None
        self.recognizer = sr.Recognizer()
        
def speak(audio):
    engine.say(audio)
    engine.runAndWait()
    print(audio)

def takeCommand():
    r = sr.Recognizer()
    
    with sr.Microphone() as source:
        print("Adjusting for ambient noise... (1 sec)")
        r.adjust_for_ambient_noise(source, duration=1)  
        
        print("Listening...")
        r.energy_threshold = 300  
        r.pause_threshold = 1
        
        audio = r.listen(source)

    try:
        print("Recognizing...")
        query = r.recognize_google(audio, language='en-in')
        print(f"User said: {query}\n")
    except sr.UnknownValueError:
        print("Sorry, I didn't catch that. Can you repeat?")
        return "None"
    except sr.RequestError:
        print("Could not connect to the speech recognition service.")
        return "None"
    
    return query.lower()

def username():
    speak("hello sir")
    speak("What should I call you sir?")
    uname = takeCommand()
    speak(f"Welcome Mister {uname}")

def wishMe():
    """Greet the user based on time"""
    hour = int(datetime.datetime.now().hour)
    if hour >= 0 and hour < 12:
        speak("Good Morning")
    elif hour >= 12 and hour < 18:
        speak("Good Afternoon Sir!")
    else:
        speak("Good Evening Sir!")
    speak("I am your virtual assistant Friday.")
    speak("How can I help you?")



def open_website(order):
    """Opens websites based on voice command"""
    words = order.split()
    site_name = words[-1]  
    url_dict = {
        "google": "https://www.google.com",
        "youtube": "https://www.youtube.com",
        "github": "https://github.com",
        "wikipedia": "https://www.wikipedia.org",
        "facebook": "https://www.facebook.com",
        "instagram": "https://www.instagram.com",
    }
    
    if site_name in url_dict:
        webbrowser.open(url_dict[site_name])
        speak(f"Opening {site_name} in Chrome...")
    else:
        webbrowser.open(f"https://{site_name}.com")
        speak(f"Trying to open {site_name} in Chrome...")

def take_photo():
    speak("Taking photo in 3 seconds...")

    cap = cv2.VideoCapture(0)  
    ret, frame = cap.read()
    
    if ret:
        cv2.imwrite("photo.jpg", frame)  
        speak("Photo captured and saved as photo.jpg.")
    else:
        speak("Sorry, I couldn't take the photo.")
    
    cap.release()  
    cv2.destroyAllWindows()

def send_email():
    speak("Please provide the recipient's email address.")
    recipient = takeCommand()
    speak("What is the subject?")
    subject = takeCommand()
    speak("What is the message?")
    message = takeCommand()
    
    email = os.getenv("EMAIL")
    password = os.getenv("EMAIL_PASSWORD")
    
    try:
        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.starttls()
        server.login(email, password)
        full_message = f"Subject: {subject}\n\n{message}"
        server.sendmail(email, recipient, full_message)
        server.close()
        speak("Email has been sent successfully.")
    except Exception as e:
        speak("Sorry, I couldn't send the email.")
        print(e)
  

def chat_with_openrouter():
    api_key = os.getenv("OPENROUTER_API_KEY")

    if api_key is None:
        speak("OpenRouter API key is missing. Please check your environment variables.")
        return

    while True:
        speak("What do you want to ask? Type 'stop' to end the conversation.")
        user_query = takeCommand()

        if user_query.lower() in ["stop", "exit"]:
            speak("Ending the conversation. Goodbye!")
            break

        url = "https://api.openrouter.ai/v1/completions"
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
        data = {
            "model": "gpt-3.5-turbo-instruct",  # Update this based on the model you want to use
            "prompt": user_query,
            "max_tokens": 100
        }

        try:
            response = requests.post(url, headers=headers, json=data)
            response.raise_for_status()  # Raise an error for bad responses
            result = response.json()

            if "choices" in result and len(result["choices"]) > 0:
                speak(result["choices"][0]["text"])
            else:
                speak("No response received from the model.")
        except requests.exceptions.HTTPError as http_err:
            speak(f"HTTP error occurred: {http_err}")
        except requests.exceptions.RequestException as req_err:
            speak(f"Request error occurred: {req_err}")
        except Exception as e:
            speak(f"Sorry, an error occurred: {str(e)}")
        
def system_control(command):
    if "shutdown" in command:
        speak("Shutting down the system.")
        os.system("shutdown /s /t 1")
    elif "restart" in command:
        speak("Restarting the system.")
        os.system("shutdown /r /t 1")
    elif "lock" in command:
        speak("Locking the system.")
        os.system("rundll32.exe user32.dll,LockWorkStation")

def play_music():
    music_dir = "C:\\Users\\aravi\\Music"  
    songs = os.listdir(music_dir)
    if songs:
        song = random.choice(songs)
        os.startfile(os.path.join(music_dir, song))
        speak("Playing music for you.")
    else:
        speak("No music files found in your directory.")

def get_weather():
    api_key = os.getenv("WEATHER_API_KEY") 
    speak("Please tell me the city name.")
    city = takeCommand()
    
    if not city or city.lower() == "none":
        speak("I didn't catch that. Please try again.")
        return

    url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={api_key}&units=metric"
    
    try:
        response = requests.get(url)
        response.raise_for_status() 
        data = response.json()

        if data.get("cod") == 200:
            weather_desc = data["weather"][0]["description"]
            temp = data["main"]["temp"]
            speak(f"The current temperature in {city} is {temp} degrees Celsius with {weather_desc}.")
        else:
            speak("Sorry, I couldn't find the weather for that city.")

    except requests.exceptions.HTTPError:
        speak("There was an error fetching the weather. Please check the city name and try again.")
    except requests.exceptions.ConnectionError:
        speak("Network error. Please check your internet connection.")
    except requests.exceptions.Timeout:
        speak("The request timed out. Try again later.")
    except requests.exceptions.RequestException as e:
        speak(f"An error occurred: {str(e)}")


def send_whatsapp_message():
    speak("Please provide the recipient's phone number with country code.")
    number = takeCommand().replace(" ", "")  # Remove spaces
    speak("What message would you like to send?")
    message = takeCommand()
    
    try:
        kit.sendwhatmsg_instantly(f"+{number}", message, 15, tab_close=True)
        speak("Message has been sent successfully.")
    except Exception as e:
        speak("Sorry, I couldn't send the message.")
        print(e)


def search_web():
    speak("What would you like to search for?")
    query = takeCommand()
    if query != "None":
        url = f"https://www.google.com/search?q={query}"
        webbrowser.open(url)
        speak(f"Here are the search results for {query}.")


def play_on_youtube():
    speak("What should I play on YouTube?")
    query = takeCommand()
    kit.playonyt(query)
    speak(f"Playing {query} on YouTube.")


def search_wikipedia():
    speak("What do you want to search on Wikipedia?")
    query = takeCommand()
    try:
        result = wikipedia.summary(query, sentences=2)
        speak(f"According to Wikipedia: {result}")
    except:
        speak("Sorry, I couldn't find that on Wikipedia.")

        
def get_news():
    try:
        api_key = os.getenv("NEWS_API_KEY") 
        url = f"https://newsapi.org/v2/top-headlines?country=us&apiKey={api_key}"
        
        response = requests.get(url)
        
        if response.status_code == 200:
            news_data = response.json()
            
            if 'articles' in news_data and news_data['articles']:
                speak("Here are the top 3 news headlines:")
                
                article_count = min(3, len(news_data['articles']))
                
                for i in range(article_count):
                    headline = news_data['articles'][i]['title']
                    speak(headline)
            else:
                speak("Sorry, I couldn't find any news articles at the moment.")
        else:
            speak(f"Sorry, I couldn't retrieve the news. Status code: {response.status_code}")
    
    except requests.exceptions.RequestException as e:
        speak(f"Sorry, there was a network error retrieving the news: {str(e)}")
    except json.JSONDecodeError:
        speak("Sorry, I received an invalid response from the news service.")
    except Exception as e:
        speak(f"Sorry, I couldn't retrieve the news: {str(e)}")


def set_alarm():
    speak("Please specify the time in HH:MM format.")
    alarm_time = takeCommand()
    
    try:
        alarm_hour, alarm_min = map(int, alarm_time.split(":"))
        while True:
            current_time = datetime.datetime.now()
            if current_time.hour == alarm_hour and current_time.minute == alarm_min:
                speak("Time to wake up!")
                os.startfile("C:\\Windows\\Media\\Alarm01.wav")  # Change path if needed
                break
            time.sleep(30)
    except:
        speak("Invalid time format. Please try again.")


def write_notes():
    speak("What would you like me to write?")
    note = takeCommand()

    if note != "None":
        with open("notes.txt", "a") as file:
            file.write(f"{datetime.datetime.now()}: {note}\n")
        speak("Note saved successfully.")
    else:
        speak("Couldn't understand the note. Please try again.")

def tell_joke():
    url = "https://v2.jokeapi.dev/joke/Any"
    response = requests.get(url).json()
    
    if response["type"] == "single":
        joke = response["joke"] 
    else:
        joke = response["setup"] + " ... " + response["delivery"]
    
    speak(joke)

if __name__ == '_main_':
    username()
    wishMe()
    
    while True:
        order = takeCommand()

        if 'how are you' in order:
            speak("I am fine, Thank you. How are you, Sir?")
            
        elif 'hello' in order or 'dai thambii' in order:
            speak("hello sir welcome you.")

        elif 'fine' in order or 'good' in order:
            speak("It's good to know that you are fine.")

        elif 'who i am' in order:
            speak("Your my Boss..")

        elif 'I love you' in order:
            speak("It is the 7th sense that destroys all other senses.")

        elif 'who are you' in order:
            speak("I am your personal assistant.")

        elif "open" in order and "chrome" not in order:
            open_website(order)

        elif "open chrome" in order or "chrome" in order:
            os.startfile("C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe")

        elif "open vscode" in order:
            os.startfile("C:\\Users\\nalla\\AppData\\Local\\Programs\\Microsoft VS Code\\Code.exe")

        elif "open edge" in order or "microsoft" in order:
            os.startfile("C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe")

        elif "open vlc" in order or "video player" in order:
            os.startfile("C:\\Program Files\\VideoLAN\\VLC\\vlc.exe")

        elif "take photo" in order or "capture image" in order:
            take_photo()

        elif "write notes" in order or "take notes" in order:
            write_notes()
            
        elif "send email" in order:
            send_email()
            
        elif "shutdown" in order or "restart" in order or "lock" in order:
            system_control(order)
            
        elif "set alarm" in order:
            set_alarm()
            
        elif "play music" in order or "Start music" in order:
            play_music()
            
        elif "today weather" in order or "weather" in order:
            get_weather()
            
        elif "search" in order or "search in chrome" in order or "website" in order or "google" in order:
            search_web()
            
        elif "news" in order or "today's news" in order:
            get_news()
            
        elif "wikipedia" in order or "search wikipedia" in order:
            search_wikipedia()
            
        elif "send whatsapp message" in order:
            send_whatsapp_message()
            
        elif "play video" in order or "play song" in order:
            play_on_youtube()
            
        elif "chat" in order or "talk to AI" in order or "AI" in order or "talk with me" in order:
            chat_with_openrouter()
            
        elif "tell me a joke" in order or "let's make fun" in order:
            tell_joke()

        elif "exit" in order or "stop" in order:
            speak("Goodbye, have a great day!")
            break
        
assistant = VirtualAssistant()
    
        
# Sample Python function that we'll call from the frontend
def process_data(input_text):
    return f"Processed: {input_text.upper()}"

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/process', methods=['POST'])
def process():
    data = request.json
    result = process_data(data.get('text', ''))
    return jsonify({'result': result})

@app.route('/api/command', methods=['POST'])
def process_command():
    data = request.json
    command = data.get('command', '')
    response = assistant.process_command(command)
    return jsonify({"response": response})

@app.route('/api/listen', methods=['GET'])
def listen():
    command = assistant.take_command()
    return jsonify({"command": command})

if __name__ == '_main_':
    app.run(debug=True, port=5000)