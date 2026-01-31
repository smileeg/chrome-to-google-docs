# Chrome to Google Docs

A Python automation tool that copies text from the active Chrome tab
and appends it to a Google Docs document.

The script connects to an already opened Chrome browser (via Remote Debugging),
reads selected text or full page content,
and inserts it into Google Docs using the official API.

---

## Features

- Copy selected text or entire page content
- Append text to an existing Google Docs document
- Configure via CLI arguments or environment variables
- Uses official Google Docs API (OAuth 2.0)
- No browser extensions required

---

## Tech Stack

- Python 3.9+
- Playwright (Chrome CDP)
- Google Docs API (OAuth 2.0)

---

## Setup

### 1. Clone repository

```bash
git clone https://github.com/smileeg/chrome-to-google-docs.git
cd chrome-to-google-docs
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
playwright install
```

### 3. Enable Google Docs API

1. Create a project in Google Cloud Console
2. Enable Google Docs API
3. Create OAuth Client ID (Desktop app)
4. Download `credentials.json` and place it in the project root

ℹ️ `credentials.json` and `token.json` must never be committed to Git.

---

## Usage

### Start Chrome with remote debugging enabled

Chrome must be started with Remote Debugging enabled so the script
can connect to your active browser session and read page content.

**Windows:**

```cmd
chrome.exe --remote-debugging-port=9222 --user-data-dir="%USERPROFILE%\chrome-debug"
```

**macOS:**

```bash
/Applications/Google\ Chrome.app/Contents/MacOS/Google\ Chrome \
--remote-debugging-port=9222 --user-data-dir="$HOME/chrome-debug"
```

### Run the script

You can provide the Google Docs URL in two ways.

**Option 1: CLI argument**

```bash
python src/copy_to_gdocs.py --doc-url "https://docs.google.com/document/d/XXXX/edit"
```

**Option 2: Environment variable**

**Windows (PowerShell):**

```powershell
$env:GDOC_URL="https://docs.google.com/document/d/XXXX/edit"
python src/copy_to_gdocs.py
```

**macOS / Linux:**

```bash
export GDOC_URL="https://docs.google.com/document/d/XXXX/edit"
python src/copy_to_gdocs.py
```

---

## How it works

1. Chrome is started with Remote Debugging enabled
2. The script connects to the active Chrome session via CDP
3. Selected text is read from the current tab
4. If no text is selected, full page content is used
5. Text is appended to the specified Google Docs document

---

## Notes

- If text is selected on the page, only the selection is copied
- If no selection is made, the entire page text is used
- Large pages may take longer to insert due to Google Docs API limits
- Secrets (`credentials.json`, `token.json`) must never be committed

---

## Roadmap

- [ ] Create new Google Docs automatically (`--new-doc`)
- [ ] Split large pages into chunks
- [ ] CLI presets and shortcuts
- [ ] Demo GIF