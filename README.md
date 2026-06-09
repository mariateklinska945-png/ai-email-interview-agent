# AI Email Interview Agent

An AI-powered personal assistant that monitors Gmail, identifies important professional opportunities, and sends Telegram notifications in real time.

## Overview

Job interview invitations, recruiter outreach, and meeting requests are often written in different ways and can easily get lost in a crowded inbox.

This project uses Gmail API, OpenAI, and Telegram to automatically:

- Monitor unread emails
- Classify email importance using an LLM
- Detect interview invitations and recruiter outreach
- Identify meeting and calendar invitations
- Send Telegram alerts for important emails
- Track processed emails to avoid duplicate notifications

## Features

✅ Gmail API integration

✅ OAuth authentication

✅ OpenAI-powered email classification

✅ Telegram notifications

✅ Processed email tracking

✅ Unread email monitoring

## Architecture

```text
Gmail
  ↓
Gmail API
  ↓
Email Filter
  ↓
OpenAI (GPT-4o-mini)
  ↓
Classification
  ↓
Telegram Notification
```

## Example Notification

```text
🎯 Important Email

From: recruiter@company.com
Subject: Product Manager Interview

Category: job_interview
Confidence: 95%

Action:
Reply within 24 hours
```

## Tech Stack

- Python
- Gmail API
- OpenAI API
- Telegram Bot API

## Setup

### 1. Clone repository

```bash
git clone https://github.com/mariateklinska945-png/ai-email-interview-agent.git
cd ai-email-interview-agent
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure environment variables

Create `.env`:

```env
OPENAI_API_KEY=
TELEGRAM_BOT_TOKEN=
TELEGRAM_CHAT_ID=
```

### 4. Configure Gmail API

1. Create a Google Cloud project
2. Enable Gmail API
3. Create OAuth Desktop credentials
4. Download credentials as:

```text
client_secret.json
```

### 5. Run

```bash
python main.py
```

## Future Improvements

- LangGraph workflow
- Google Calendar integration
- Automatic event creation
- Interview detail extraction
- Multi-user support
- Web dashboard

## Author

Anna Teklinska

Product Manager with experience in fintech, payments, blockchain, and AI-powered workflows.