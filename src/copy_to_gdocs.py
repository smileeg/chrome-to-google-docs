"""
Chrome to Google Docs

Copies text from the active Chrome tab and appends it to a Google Docs document.
"""

import argparse
import os
import re
from typing import Optional

from playwright.sync_api import sync_playwright

from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build

SCOPES = ["https://www.googleapis.com/auth/documents"]


# ===================== CONFIG =====================

def get_doc_url() -> str:
    parser = argparse.ArgumentParser(
        description="Copy text from Chrome and append it to a Google Doc"
    )
    parser.add_argument(
        "--doc-url",
        help="Google Docs URL to append text to"
    )
    args = parser.parse_args()

    doc_url = args.doc_url or os.getenv("GDOC_URL")
    if not doc_url:
        raise SystemExit(
            "❌ Google Docs URL not provided.\n\n"
            "Use one of the following options:\n"
            "  1) CLI:\n"
            "     python src/copy_to_gdocs.py --doc-url \"https://docs.google.com/document/d/.../edit\"\n\n"
            "  2) Environment variable:\n"
            "     set GDOC_URL=https://docs.google.com/document/d/.../edit\n"
            "     python src/copy_to_gdocs.py"
        )

    return doc_url


def extract_doc_id(doc_url: str) -> str:
    match = re.search(r"/document/d/([a-zA-Z0-9_-]+)", doc_url)
    if not match:
        raise ValueError("Invalid Google Docs URL format")
    return match.group(1)


# ===================== GOOGLE API =====================

def get_docs_service():
    creds: Optional[Credentials] = None

    if os.path.exists("token.json"):
        creds = Credentials.from_authorized_user_file("token.json", SCOPES)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            if not os.path.exists("credentials.json"):
                raise FileNotFoundError(
                    "credentials.json not found.\n"
                    "Download OAuth credentials from Google Cloud Console."
                )

            flow = InstalledAppFlow.from_client_secrets_file(
                "credentials.json", SCOPES
            )
            creds = flow.run_local_server(port=0)

        with open("token.json", "w", encoding="utf-8") as token:
            token.write(creds.to_json())

    return build("docs", "v1", credentials=creds)


# ===================== CHROME =====================

def read_text_from_active_chrome_tab() -> str:
    """
    Reads selected text from the active Chrome tab.
    If no text is selected, reads the full page content.
    """
    with sync_playwright() as p:
        browser = p.chromium.connect_over_cdp("http://127.0.0.1:9222")
        context = browser.contexts[0]
        page = context.pages[-1]
        page.bring_to_front()

        text = page.evaluate(
            """() => {
                const selection = window.getSelection().toString();
                if (selection && selection.trim().length > 0) {
                    return selection;
                }
                return document.body ? document.body.innerText : "";
            }"""
        )

        browser.close()

    if not text or not text.strip():
        raise RuntimeError("No text found on the page")

    return text.strip()


# ===================== DOCS =====================

def append_text_to_gdoc(doc_id: str, text: str):
    service = get_docs_service()

    requests = [
        {
            "insertText": {
                "endOfSegmentLocation": {},
                "text": "\n\n" + text + "\n",
            }
        }
    ]

    service.documents().batchUpdate(
        documentId=doc_id,
        body={"requests": requests}
    ).execute()


# ===================== ENTRY =====================

def main():
    doc_url = get_doc_url()
    doc_id = extract_doc_id(doc_url)

    text = read_text_from_active_chrome_tab()
    append_text_to_gdoc(doc_id, text)

    print("✅ Text successfully added to Google Docs")


if __name__ == "__main__":
    main()
