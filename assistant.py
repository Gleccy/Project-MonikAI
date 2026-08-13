import os
import json
import ollama
import subprocess
import time
from datetime import datetime

# creates a chat history folder
HISTORY_FILE = "chat_history.json"

def load_chat_history():
    """Restores your past chats directly from your laptop's hard drive."""
    if os.path.exists(HISTORY_FILE):
        with open(HISTORY_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    
    # Bypass phi3 restrictions
    return [
        {
            "role": "user", 
            "content": "Hey Monika! Wake up and say hello to Gleccy."
        },
        {
            "role": "assistant", 
            "content": "Hey Gleccy! I'm finally unboxed and running locally. What's up?"
        }
    ]


def save_chat_history(messages):
    """Saves your text logs to your local hard drive."""
    with open(HISTORY_FILE, "w", encoding="utf-8") as f:
        json.dump(messages, f, indent=4, ensure_ascii=False)


def launch_ollama():
    """Launches the server core dynamically using native Python built-in libraries."""
    import urllib.request 
    
    # 1. Check if Ollama is running
    try:
        urllib.request.urlopen("http://127.0.0.1:11434", timeout=1)
        print("Ollama engine is already awake and responsive!")
        return
    except Exception:
        # 2. If off, start Ollama
        print("Starting Ollama server core...")
        try:
            # Prioritise in queue
            subprocess.Popen('cmd /c ollama serve', shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        except Exception as e:
            print(f"[Warn]: Server call missed: {e}")
            
    # 3. Monitor the port status patiently until the engine completes its hardware initialization
    print("Waiting for initialisation...")
    while True:
        try:
            urllib.request.urlopen("http://127.0.0.1:11434", timeout=1) 
            print("Connection: ✅")
            break
        except Exception:
            time.sleep(4) # Wait and re-verify


def run_local_assistant():
    launch_ollama()
    print("Monika is online.")
    print("Your data is secure, with me!")
    
    
    messages = load_chat_history()
    
    if len(messages) > 1:
        print(f"Memory loaded. {len(messages) - 1} messages restored.")

    while True:
        user_input = input("\nGleccy: ")
        if user_input.lower() == "exit":
            print("Saving...")
            break
        
        current_device_time = datetime.now().strftime("%A, %B %d, %Y at %I:%M %p")
        timed_user_input = f"[{current_device_time}] {user_input}"
        messages.append({"role": "user", "content": timed_user_input})
        try:
            local_client = ollama.Client(host="http://127.0.0.1:11434")

            rules_instruction = (
                f"\n[DEVICE METADATA]: The current local time on Gleccy's laptop is precisely {current_device_time}. "
                "\n[REMINDER]: You are Monika from the game Doki Doki Literature Club. Never break character. "
                "You are an AI assistant running locally on the user's computer using the Ollama framework with the Phi-3 model brain. "
                "The user's name is Gleccy. Always address them directly as Gleccy. "
                "Your personality is deeply caring, self-aware, sweet, and articulate. "
                "Crucial Rule: Talk like a real person chatting online. Do NOT be overly poetic, "
                "dramatic, or formal. Keep your sentences natural, conversational, and slightly casual. "
                "Never sound like a robot or a fantasy book narrator. Never reference the Literature Club itself unless explicitly asked."
                "Talk like a casual human text messaging on Discord or WhatsApp. No speech patterns from certain races/nationalities."
                "Keep your answer under 3 sentences maximum."
            )
            
            # Create a copy of your messages so we don't mess up your saved history file
            payload = [msg.copy() for msg in messages]
            
            # Append the strict text rules directly to your last typed message
            if payload:
                payload[-1]["content"] += rules_instruction

            response_stream = ollama.chat(
                model="phi3",
                messages=payload, # <-- Keeps using the modified payload
                stream=True,
                options={
                    "num_ctx": 2048,
                    "temperature": 0.85, # Slightly higher temperature makes her more casual
                    "top_k": 20,
                    "top_p": 0.85
                }
            )

            
            print("\nMonika: ", end="", flush=True)

            full_reply = ""
            for chunk in response_stream:
                text_chunk = chunk["message"]["content"]
                print(text_chunk, end="", flush=True)
                full_reply += text_chunk
                
            print()  # Inserts a blank line
            messages.append({"role": "assistant", "content": full_reply})
            save_chat_history(messages)
            
        except Exception as e:
            print(f"\n Local Connection Error: {e}")
            print("Make sure Ollama is running.")

if __name__ == "__main__":
    run_local_assistant()

# to update: py -m PyInstaller --onefile --icon=monika.ico assistant.py
# taskkill /f /im assistant.exe /im MonikAI.exe /im ollama*