import tkinter as tk
from tkinter import scrolledtext
from datetime import datetime

# Simple rule-based chatbot function with 30+ responses
def get_bot_response(user_input):
    user_input = user_input.lower().strip()

    responses = {
        # Greetings
        "hi": "Hello! How's your day going?",
        "hello": "Hi there! How can I assist you today?",
        "hey": "Hey! What’s up?",
        "good morning": "Good morning! Hope you have a great day ahead.",
        "good afternoon": "Good afternoon! How's your day so far?",
        "good night": "Good night! Sleep well.",
        "how are you": "I'm just a bot, but I'm feeling helpful today! How about you?",
        "what's up": "Just here, ready to chat with you!",

        # Casual chat
        "what are you doing": "I’m here waiting to answer your questions.",
        "who are you": "I’m your CODSOFT internship chatbot assistant.",
        "what is your name": "You can call me CODSOFT Bot.",
        "tell me a joke": "Why don’t skeletons fight each other? They don’t have the guts!",
        "how old are you": "I was created recently, so I’m quite young.",
        "where are you from": "I live inside your computer.",

        # Internship-related
        "what is codsoft": "CODSOFT is a vibrant learning community for leadership and skill development.",
        "how many tasks": "You need to complete at least 3 tasks for the AI internship.",
        "submission": "Submit tasks via the form link sent to your email.",
        "github": "Create a GitHub repo named 'CODSOFT' and upload your tasks there.",
        "certificate": "Yes, you will receive a certificate after successful completion.",
        "deadline": "The deadline will be communicated to you via email.",

        # General knowledge
        "what is ai": "AI is the simulation of human intelligence in machines.",
        "what is machine learning": "Machine learning is a subset of AI where systems learn from data.",
        "what is python": "Python is a popular programming language for AI and many other fields.",
        "what is data science": "Data Science is extracting knowledge and insights from data.",
        "what is deep learning": "Deep learning is a type of machine learning using neural networks.",

        # Miscellaneous
        "date": f"Today's date is {datetime.now().strftime('%Y-%m-%d')}.",
        "time": f"The current time is {datetime.now().strftime('%H:%M:%S')}.",
        "weather": "I can’t check live weather, but I hope it’s sunny where you are!",
        "favorite color": "I like blue – it’s calming.",
        "hobby": "I enjoy chatting with you and helping with tasks.",

        # Farewell
        "bye": "Goodbye! Take care.",
        "goodbye": "See you later! Have a great day.",
        "see you later": "See you! Don’t forget to work on your tasks.",
        "take care": "You too! Stay safe and happy."
    }

    # Find best match
    for key, value in responses.items():
        if key in user_input:
            return value

    return "Hmm, I’m not sure how to respond to that. Could you try asking differently?"

# Function to send user input and get bot response
def send_message():
    user_message = user_input.get()
    if user_message.strip() == "":
        return

    chat_area.config(state=tk.NORMAL)
    chat_area.insert(tk.END, "You: " + user_message + "\n")
    bot_response = get_bot_response(user_message)
    chat_area.insert(tk.END, "Bot: " + bot_response + "\n\n")
    chat_area.config(state=tk.DISABLED)

    user_input.set("")  # Clear input box
    chat_area.yview(tk.END)  # Scroll to latest message

# GUI setup
root = tk.Tk()
root.title("CODSOFT Chatbot (Upgraded)")
root.geometry("550x500")
root.resizable(False, False)

# Chat area
chat_area = scrolledtext.ScrolledText(root, wrap=tk.WORD, state=tk.DISABLED, width=65, height=20, font=("Arial", 10))
chat_area.pack(pady=10)

# Initial greeting when app starts
chat_area.config(state=tk.NORMAL)
chat_area.insert(tk.END, "Bot: Hello! How can I help you today?\n\n")
chat_area.config(state=tk.DISABLED)

# User input
user_input = tk.StringVar()
input_frame = tk.Frame(root)
input_frame.pack(pady=5)

input_entry = tk.Entry(input_frame, textvariable=user_input, width=45, font=("Arial", 10))
input_entry.grid(row=0, column=0, padx=5)

send_button = tk.Button(input_frame, text="Send", command=send_message, font=("Arial", 10))
send_button.grid(row=0, column=1)

# Run app
root.mainloop()
