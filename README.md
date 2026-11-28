# DanFileConvertBot

A Telegram bot that converts Word↔PDF and extracts text from PDF.

## Features
- Word (.docx) → PDF
- PDF → Word (.docx) (text-based PDFs only)
- PDF → TXT
- Inline menu, help, about, error handling

## Local Run
1. `python -m venv venv && source venv/bin/activate`
2. `pip install -r requirements.txt`
3. Install LibreOffice: `sudo apt install libreoffice-writer` (Linux) / `brew install libreoffice` (macOS)
4. `cp .env.example .env` and set `BOT_TOKEN`
5. `python main.py`

## Deploy to Railway
1. Push this repo to GitHub.
2. Railway → New Project → Deploy from GitHub repo.
3. Add variable `BOT_TOKEN` in Railway service settings.
4. Railway auto-detects Dockerfile and deploys.
