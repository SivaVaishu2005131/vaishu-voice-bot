FROM python:3.11-slim

WORKDIR /app

# SDL / audio libraries for pygame in Linux
RUN apt-get update && apt-get install -y --no-install-recommends \
    libsdl2-mixer-2.0-0 \
    libsdl2-2.0-0 \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

ENV SDL_AUDIODRIVER=disk
ENV SDL_AUDIODEV=/tmp/sdl_audio.wav

CMD ["python", "voice_bot.py"]
