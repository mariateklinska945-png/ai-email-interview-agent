import os
import json
import requests
from dotenv import load_dotenv

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

from langchain_openai import ChatOpenAI


SCOPES = ["https://www.googleapis.com/auth/gmail.readonly"]
PROCESSED_FILE = "processed_emails.json"

load_dotenv()

llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)


def authenticate_gmail():
    creds = None

    if os.path.exists("token.json"):
        creds = Credentials.from_authorized_user_file("token.json", SCOPES)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(
                "client_secret.json",
                SCOPES
            )
            creds = flow.run_local_server(port=0)

        with open("token.json", "w") as token:
            token.write(creds.to_json())

    return build("gmail", "v1", credentials=creds)


def load_processed_ids():
    if not os.path.exists(PROCESSED_FILE):
        return set()

    with open(PROCESSED_FILE, "r") as f:
        return set(json.load(f))


def save_processed_ids(processed_ids):
    with open(PROCESSED_FILE, "w") as f:
        json.dump(list(processed_ids), f)


def classify_email(subject, sender, snippet):
    prompt = f"""
You are Anna's intelligent personal email agent.

Decide if this email is important enough to notify Anna on Telegram.

Important means:
- job interview invitation
- recruiter call
- hiring process update
- meeting invitation
- calendar / Zoom / Google Meet / Teams invitation
- startup accelerator or professional opportunity
- message that requires a timely reply

Not important:
- newsletters
- marketing
- Slack digests
- shopping promotions
- random notifications
- receipts

Return ONLY valid JSON. No markdown.

{{
  "important": true,
  "category": "job_interview",
  "confidence": 0.95,
  "reason": "short reason",
  "suggested_action": "short action for Anna"
}}

Email:
Sender: {sender}
Subject: {subject}
Snippet: {snippet}
"""

    response = llm.invoke(prompt).content

    try:
        return json.loads(response)
    except json.JSONDecodeError:
        return {
            "important": False,
            "category": "other",
            "confidence": 0,
            "reason": "Could not parse AI response",
            "suggested_action": "Check manually"
        }


def send_telegram_message(text):
    bot_token = os.getenv("TELEGRAM_BOT_TOKEN")
    chat_id = os.getenv("TELEGRAM_CHAT_ID")

    if not bot_token or not chat_id:
        print("Telegram not configured. Check .env")
        return

    url = f"https://api.telegram.org/bot{bot_token}/sendMessage"

    response = requests.post(url, data={
        "chat_id": chat_id,
        "text": text
    })

    if response.status_code == 200:
        print("Telegram notification sent.")
    else:
        print("Telegram error:", response.text)


def get_recent_emails(service):
    processed_ids = load_processed_ids()

    results = service.users().messages().list(
        userId="me",
        maxResults=10,
        q="is:unread newer_than:1d"
    ).execute()

    messages = results.get("messages", [])

    if not messages:
        print("No unread recent emails found.")
        return

    for msg in messages:
        message_id = msg["id"]

        if message_id in processed_ids:
            print(f"Skipping already processed email: {message_id}")
            continue

        message = service.users().messages().get(
            userId="me",
            id=message_id,
            format="metadata",
            metadataHeaders=["From", "Subject", "Date"]
        ).execute()

        headers = message["payload"]["headers"]

        subject = next((h["value"] for h in headers if h["name"] == "Subject"), "")
        sender = next((h["value"] for h in headers if h["name"] == "From"), "")
        date = next((h["value"] for h in headers if h["name"] == "Date"), "")
        snippet = message.get("snippet", "")

        classification = classify_email(subject, sender, snippet)

        print("------")
        print("From:", sender)
        print("Subject:", subject)
        print("Date:", date)
        print("AI:", classification)

        if classification.get("important") is True:
            notification = f"""🎯 Important Email

From: {sender}
Subject: {subject}

Category: {classification.get("category")}
Confidence: {classification.get("confidence")}
Reason: {classification.get("reason")}

Action:
{classification.get("suggested_action")}
"""
            send_telegram_message(notification)

        processed_ids.add(message_id)

    save_processed_ids(processed_ids)


if __name__ == "__main__":
    service = authenticate_gmail()
    get_recent_emails(service)