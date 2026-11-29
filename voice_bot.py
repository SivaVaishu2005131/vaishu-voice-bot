import os, time, pygame
from gtts import gTTS
pygame.mixer.init()
while True:
    msg = input("type message(or 'exit'):").strip()
    if msg.lower() == "exit":
        break
    if not msg:
        continue
    reply = f"Vaishnavi, I heard: {msg}"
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