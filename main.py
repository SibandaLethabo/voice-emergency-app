import os
import sys
import queue
import sounddevice as sd
import json
from vosk import Model, KaldiRecognizer
import wave
import requests
import smtplib
from email.mime.text import MIMEText
import webbrowser
import datetime
import time

trusted_contacts = [
    {"name": "Mom", "phone": "+27000000000", "email": "mom@example.com"},
    {"name": "Sister", "phone": "+27111111111", "email": "sister@example.com"},
    {"name": "Friend", "phone": "+27222222222", "email": "friend@example.com"},
]

def alert_trusted_circle(location):
    coords = location.get('loc', 'Unavailable')
    map_link = f"https://maps.google.com/?q={coords}"
    message = f"Emergency Alert \nThe sender is in danger.\nLocation: {map_link}"

    print("\nAlerting your trusted circle...")

    for contact in trusted_contacts:
        print(f"Preparing alert for {contact['name']}...")
        open_sms_draft(message, contact["phone"])
        send_email_to_contact(contact["email"], contact["name"], message)

def send_email_to_contact(email, name, message_body):
    sender_email = os.getenv("EMAIL_USER")
    app_password = os.getenv("EMAIL_PASS")

    subject = f"Emergency Alert: {name}, check this!"

    body = f"""
    Dear {name},

    This is an emergency alert from your trusted contact.

    {message_body}

    Please check in with them immediately.

    Stay safe,
    SafeSay System
    """

    msg = MIMEText(body)
    msg["Subject"] = subject
    msg["From"] = sender_email
    msg["To"] = email

    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(sender_email, app_password)
            server.sendmail(sender_email, email, msg.as_string())
            print(f"Email sent to {name} at {email}")
    except Exception as e:
        print(f"Failed to email {name}: {e}")

MODEL_PATH = "model/vosk-model-small-en-us-0.15"

if not os.path.exists(MODEL_PATH):
    print("Please download the model and unpack it into the model folder.")
    sys.exit(1)

def emergency_chatbot():
    print("\nEmergency Chatbot Activated")
    print("I'm here to help you. Please choose an option:")
    
    options = {
        "1": "I'm being followed",
        "2": "I feel unsafe",
        "3": "There's a medical emergency",
        "4": "I'm lost",
        "5": "Exit chatbot"
    }    

    for key, value in options.items():
        print(f"{key}. {value}")
    choice = input("\nEnter the number that best describes your situation: ").strip()
    location = get_location()
    coords = location.get("loc", "Unavailable") if location else "Unavailable"
    map_link = f"https://maps.google.com/?q={coords}"

    if choice == "1":
        open_sms_draft(f"I'm being followed! Here's my location: {map_link}", "+27686639872")
    elif choice == "2":
        open_sms_draft(f"I feel unsafe. My location is: {map_link}", "+27686639872")
    elif choice == "3":
        open_sms_draft(f"Medical emergency! Location: {map_link}", "+27686639872")
    elif choice == "4":
        open_sms_draft(f"I'm lost. Can you find me at: {map_link}", "+27686639872")
    elif choice == "5":
        print("\nExiting chatbot. Stay safe! 💙")
    else:
        print("\nInvalid choice. Please try again.")
        emergency_chatbot()

def simulate_live_location_tracking(duration=180, interval=30):
    print("\nStarting simulated live GPS tracking...")
    start_time = time.time()
    while (time.time() - start_time) < duration:
        location = get_location()
        if location:
            coords = location.get('loc', 'Unavailable')
            timestamp = datetime.datetime.now().strftime("%H:%M:%S")
            print(f"[{timestamp}] Updated location: https://maps.google.com/?q={coords}")
        else:
            print("Unable to get updated location.")
        time.sleep(interval)
    print("Live tracking simulation ended.")

def get_location():
    try:
        response = requests.get("https://ipinfo.io/json")
        data = response.json()
        return {
            "ip": data.get("ip"),
            "city": data.get("city"),
            "region": data.get("region"),
            "country": data.get("country"),
            "loc": data.get("loc")
        }
    except Exception as e:
        print("Error getting location:", e)
        return None

def open_sms_draft(message, number):
    sms_url = f"sms:{number}?body={message}"
    webbrowser.open(sms_url)

def detect_emotion_from_text(text):
    fear_keywords = ["i'm scared", "panic", "please hurry", "help me", "terrified", "afraid", "frightened"]
    anger_keywords = ["leave me alone", "stop it", "go away", "get away", "angry", "furious"]
    text_lower = text.lower()
    if any(word in text_lower for word in fear_keywords):
        return "fear"
    elif any(word in text_lower for word in anger_keywords):
        return "anger"
    else:
        return "neutral"

def send_emergency_email(location_data, detected_emotion):
    sender_email = "youremail@gmail.com"
    app_password = "your-app-password"
    recipient_email = "trustedcontact@example.com"

    subject = "Emergency Alert: 'Help' Triggered"

    body = f"""
    This is an automated alert from the SafeSay emergency system.

    Trigger word 'help' was detected.
    Detected emotion: {detected_emotion}

    Location info:
    IP Address: {location_data.get("ip")}
    City: {location_data.get("city")}
    Region: {location_data.get("region")}
    Country: {location_data.get("country")}
    Coordinates: {location_data.get("loc")}
    Google Maps Link: https://maps.google.com/?q={location_data.get("loc", "N/A")}

    Please check in with the sender immediately.
    """

    message = MIMEText(body)
    message["Subject"] = subject
    message["From"] = sender_email
    message["To"] = recipient_email

    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(sender_email, app_password)
            server.sendmail(sender_email, recipient_email, message.as_string())
            print("Emergency email sent successfully.")
    except Exception as e:
        print(f"Failed to send email: {e}")

def activate_panic_mode(location_data, detected_emotion):
    print("\nPanic Mode Activated")

    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"[{timestamp}] Emergency triggered")
    print(f"Detected emotion: {detected_emotion}")

    if location_data:
        print("Location info")
        print(f"IP: {location_data['ip']}")
        print(f"City: {location_data['city']}")
        print(f"Region: {location_data['region']}")
        print(f"Country: {location_data['country']}")
        print(f"Coordinates: {location_data['loc']}")
    else:
        print("Location unavailable")

    print("Recording audio... (simulated)")
    print("Screen locked. (simulated)")

    alert_message = f"""
    PANIC MODE TRIGGERED!
    Location:
    https://maps.google.com/?q={location_data.get('loc', 'unknown')}
    Time: {timestamp}
    Detected emotion: {detected_emotion}
    """
    trusted_contact = "+27686639872"
    open_sms_draft(alert_message, trusted_contact)

    print("Alert sent to trusted contacts.\n")
    print("Starting live location tracking...")

    simulate_live_location_tracking(duration=120, interval=30)

model = Model(MODEL_PATH)
samplerate = 16000
q = queue.Queue()

def callback(indata, frames, time, status):
    if status:
        print(status)
    q.put(bytes(indata))

rec = KaldiRecognizer(model, samplerate)

print("Listening for trigger words ['help', 'panic', 'emergency', 'danger', 'assistance']... Speak into your mic.")
print("Debug: Say something to test speech recognition...")


with sd.RawInputStream(samplerate=samplerate,
blocksize=8000, dtype='int16',
channels=1, callback=callback):
    
    while True:
        data = q.get()
        if rec.AcceptWaveform(data):
            result = json.loads(rec.Result())
            text = result.get("text","").strip()
            
            if text:
                print("Heard:", text)

            trigger_words = ["help", "panic", "emergency", "danger", "assistance"]
            detected_trigger = None
            
            for word in trigger_words:
                if word in text.lower():
                    detected_trigger = word
                    break
            
            if detected_trigger:
                print(f"Trigger word '{detected_trigger}' detected! Initiating response...")
                
                detected_emotion = detect_emotion_from_text(text)
                print(f"Simulated emotion detected: {detected_emotion}")
                
                location = get_location()
                
                if detected_trigger == "panic":
                    print("Initiating panic mode...")
                    activate_panic_mode(location, detected_emotion)
                else:
                    print("Sending emergency alerts...")
                    if location:
                        print("Location info:")
                        print(f"IP: {location['ip']}")
                        print(f"City: {location['city']}")
                        print(f"Region: {location['region']}")
                        print(f"Country: {location['country']}")
                        print(f"Coordinates: {location['loc']}")

                        send_emergency_email(location, detected_emotion)

                        coords = location.get('loc', 'not available')
                        emergency_message = f"Emergency! I need help. My approximate location is: https://maps.google.com/?q={coords}"
                        emergency_message += f"\nTrigger word: {detected_trigger}"
                        emergency_message += f"\nDetected emotion: {detected_emotion}"
                        trusted_contact = "+27686639872" 
                        open_sms_draft(emergency_message, trusted_contact)
                        
                    else:
                        print("Could not retrieve location information to send alerts.")
                
                break