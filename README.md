services:
  voice-bot:
    build: .
    container_name: vaishu-voice-bot
    stdin_open: true
    tty: true