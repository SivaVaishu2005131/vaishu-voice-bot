cat << 'EOF' > voice_bot.py
import datetime
import json
import os
import re
import time
import urllib.error
import urllib.request

API_KEY = os.environ.get("GEMINI_API_KEY", "").strip()
MODEL = "gemini-2.5-flash"

AUDIO_OK = False
try:
    import pygame
    from gtts import gTTS
    pygame.mixer.init()
    AUDIO_OK = True
except Exception:
    AUDIO_OK = False

SR_OK = False
try:
    import speech_recognition as sr
    SR_OK = True
except Exception:
    SR_OK = False

LANG_MAP = {
    "te": "Telugu",
    "hi": "Hindi",
    "ta": "Tamil",
    "kn": "Kannada",
    "ml": "Malayalam",
    "en": "English",
}

def detect_lang_code(text):
    low = text.lower()
    if re.search(r"[\u0c00-\u0c7f]", text) or "in telugu" in low or "telugu lo" in low:
        return "te"
    if re.search(r"[\u0900-\u097f]", text) or "in hindi" in low or "hindi mein" in low or "hindi me" in low:
        return "hi"
    if re.search(r"[\u0b80-\u0bff]", text) or "in tamil" in low or "tamil la" in low:
        return "ta"
    if re.search(r"[\u0c80-\u0cff]", text) or "in kannada" in low:
        return "kn"
    if re.search(r"[\u0d00-\u0d7f]", text) or "in malayalam" in low:
        return "ml"
    return "en"

def listen_voice(lang_code="en"):
    if not SR_OK:
        print("SpeechRecognition install avvaledu. Text input vadandi.")
        return ""
    recognizer = sr.Recognizer()
    recognizer.dynamic_energy_threshold = True
    recognizer.pause_threshold = 0.8
    try:
        with sr.Microphone() as source:
            print("Listening... matladandi (konchem noise unna clear ga matladandi)...")
            recognizer.adjust_for_ambient_noise(source, duration=0.6)
            audio = recognizer.listen(source, timeout=6, phrase_time_limit=10)
        try:
            text = recognizer.recognize_google(audio, language=f"{lang_code}-IN" if lang_code in {"te", "hi", "ta", "kn", "ml"} else "en-IN")
        except Exception:
            text = recognizer.recognize_google(audio)
        print(f"You said: {text}")
        return text.strip()
    except sr.WaitTimeoutError:
        print("Voice vinipinchaledu (timeout).")
        return ""
    except Exception as e:
        print(f"Mic capture error: {e}")
        return ""

def ask_gemini(question, lang_name, mode="private"):
    if not API_KEY:
        return "GEMINI_API_KEY set cheyaledu. Mundu key set chesi malli try cheyyi."

    now_str = datetime.datetime.now().strftime("%I:%M %p, %d %b %Y")
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent?key={API_KEY}"

    if mode == "public":
        style_note = (
            "Public helper mode: Keep the explanation very simple, polite, clear, and easy to understand "
            "even for someone with low literacy or visiting from another state. If the user asks to explain "
            "in another language, use that requested language."
        )
    else:
        style_note = (
            "Private learning/confidence mode: Be encouraging, clear, and concise. "
            "If the user asks to explain in another language, use that requested language."
        )

    prompt = (
        f"Current time: {now_str}. {style_note} "
        f"Answer in {lang_name} unless another target language is explicitly requested in the question. "
        f"Do not use *, #, or bullet symbols. "
        f"Question: {question}"
    )
    payload = {"contents": [{"parts": [{"text": prompt}]}]}
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=25) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            candidates = data.get("candidates", [])
            if candidates:
                parts = candidates[0].get("content", {}).get("parts", [])
                answer = "".join(p.get("text", "") for p in parts).strip()
                if answer:
                    return answer
        return "Empty response vachindi."
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="ignore")
        return f"API HTTP {e.code} error: {body[:160]}"
    except Exception as e:
        return f"Request error: {e}"

def speak_text(text, lang_code):
    if not AUDIO_OK:
        return
    fname = "reply.mp3"
    clean_text = text.replace("*", "").replace("#", "")
    try:
        gTTS(text=clean_text, lang=lang_code).save(fname)
        pygame.mixer.music.load(fname)
        pygame.mixer.music.play()
        while pygame.mixer.music.get_busy():
            time.sleep(0.1)
        pygame.mixer.music.unload()
    except Exception:
        pass
    finally:
        if os.path.exists(fname):
            os.remove(fname)

if __name__ == "__main__":
    mode = "private"
    input_mode = "text"
    print("Ready! Commands: /voice, /text, /private, /public, exit")
    while True:
        if input_mode == "voice":
            cmd = input(f"[{mode} | VOICE] Press Enter to speak (or type /text, /public, /private, exit):").strip()
            if cmd.lower() == "exit":
                break
            if cmd.lower() == "/text":
                input_mode = "text"
                continue
            if cmd.lower() == "/private":
                mode = "private"
                print("Switched to PRIVATE mode.")
                continue
            if cmd.lower() == "/public":
                mode = "public"
                print("Switched to PUBLIC mode.")
                continue
            msg = listen_voice()
            if not msg:
                continue
        else:
            msg = input(f"[{mode} | TEXT] Type message (or /voice, /public, /private, exit):").strip()
            if msg.lower() == "exit":
                break
            if not msg:
                continue
            if msg.lower() == "/voice":
                input_mode = "voice"
                print("Switched to VOICE input mode.")
                continue
            if msg.lower() == "/private":
                mode = "private"
                print("Switched to PRIVATE mode.")
                continue
            if msg.lower() == "/public":
                mode = "public"
                print("Switched to PUBLIC mode.")
                continue

        lang_code = detect_lang_code(msg)
        if "in telugu" in msg.lower() or "telugu lo" in msg.lower():
            lang_code = "te"
        elif "in hindi" in msg.lower() or "hindi mein" in msg.lower():
            lang_code = "hi"
        elif "in tamil" in msg.lower():
            lang_code = "ta"
        elif "in kannada" in msg.lower():
            lang_code = "kn"
        elif "in malayalam" in msg.lower():
            lang_code = "ml"

        lang_name = LANG_MAP.get(lang_code, "English")
        reply = ask_gemini(msg, lang_name, mode=mode)
        print(reply)
        speak_text(reply, lang_code)
EOF
