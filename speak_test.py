import time, pygame
from gtts import gTTS
gTTS("Namaskaram Vaishnavi,speaker working!", lang="en").save("out.mp3")
pygame.mixer.init()
pygame.mixer.music.load("out.mp3")
pygame.mixer.music.play()
time.sleep(3)