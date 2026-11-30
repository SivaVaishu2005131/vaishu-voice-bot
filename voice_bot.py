import os
import re
import time
import pygame
from gtts import gTTS

pygame.mixer.init()

# Public/noisy place lo noise/accidental symbols tagginchi clean user voice text ni filter chestundi
NOISE_ONLY_TOKENS = {"hmm", "uh", "um", "ah", "oh", "noise", "background"}


def clean_voice_input(raw_text: str):
    if not raw_text:
        return None, "Empty voice/input ignored."

    # Extra spaces and noisy punctuation/symbols remove chesi clean text teesukuntundi
    cleaned = re.sub(r"[^a-zA-Z0-9\s\u0c00-\u0c7f\u0c80-\u0cff]", " ", raw_text)
    cleaned = " ".join(cleaned.split()).strip()

    if not cleaned:
        return None, "Background noise or stray sound detected; please speak clearly."

    words = cleaned.lower().split()
    # Very short single-character accidental noise or pure filler noise ignore chestundi
    if len(words) == 1 and (len(words[0]) < 2 or words[0] in NOISE_ONLY_TOKENS):
        return None, "Unclear/background sound filtered out; say a clear phrase."

    return cleaned, None


while True:
    raw_msg = input("Speak/type message (or 'exit'): ").strip()
    if raw_msg.lower() == "exit":
        break

    clean_msg, err = clean_voice_input(raw_msg)
    if not clean_msg:
        print(f"[Noise Filter]: {err}")
        continue

    reply = f"Vaishnavi, I heard clearly: {clean_msg}"
    print(reply)

    fname = "reply.mp3"
    gTTS(text=reply, lang="en").save(fname)
    pygame.mixer.music.load(fname)
    pygame.mixer.music.play()
    while pygame.mixer.music.get_busy():
        time.sleep(0.1)
    pygame.mixer.music.unload()
    if os.path.exists(fname):
        os.remove(fname)
