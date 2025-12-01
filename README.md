# CRR-G MVP — Gemini + Google CSE Integration

This project is Comprehensive Research and Report Generator (CRR-G) MVP that wires the Planner, Researcher, and Synthesizer
agents to **Gemini** (via `google-generativeai` client) and **Google Custom Search (CSE)**.

Features
- Planner uses Gemini to create a 3-section outline.
- Researcher uses Google CSE (Custom Search JSON API) to fetch grounded facts for the Body section.
- Synthesizer uses Gemini to draft a factual report, integrating a MemoryBank entry saved by Researcher.
- Observability via simple logs, progress steps, and a UI to Start/Stop and Download the report.
- Safe fallback to **mocked** behavior when API keys are missing (so you can run locally immediately).

## Quickstart

1. Create and activate virtualenv:
   ```bash
   python -m venv .venv
   source .venv/bin/activate
   ```
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Copy `.env.example` to `.env` and fill values (optional for real services):
   - GEMINI_API_KEY: API key for Gemini (Google Generative AI)
   - GOOGLE_API_KEY: Google API key for Custom Search JSON API
   - GOOGLE_CSE_ID: Custom Search Engine ID to use for searches
4. Run the app:
   ```bash
   python app.py
   ```
5. Open http://localhost:8080

## Notes
- If you do not supply GEMINI_API_KEY or GOOGLE_API_KEY, the app will use mocked responses.
- The code is intentionally clear about where to customize model names, timeouts, and embedding storage.
- Use `Dockerfile` to containerize for Cloud Run / Vertex deployment.


## Instructions for getting API keys
- GEMINI_API_KEY: This is your Google AI Studio API key.

## Steps

1. Go to Google AI Studio: https://ai.google.dev/gemini-api
2. Sign in with your Google account.
3. Go to API Keys (left sidebar).
4. Click Create API Key → choose "Create API key in Google AI Studio"
5. Copy your API key → paste into .env:
GEMINI_API_KEY=xxxxxxxxxxxxxxxx

- GOOGLE_API_KEY: This is Google Cloud API Key for Custom Search API.

## Steps
1. Create a Google Cloud Project at https://console.cloud.google.com Click Project dropdown → New Project
Give any name → create.

2. Enable the Custom Search API
Go to: https://console.cloud.google.com/apis/library/customsearch.googleapis.com
Click Enable.

3. Create API Key
Go to: https://console.cloud.google.com/apis/credentials
Click Create Credentials → API key
Copy it → use as:
GOOGLE_API_KEY=yyyyyyyyyyyyyyyy

4. Restrict this key
Click the key → restrict to:
API restrictions → Custom Search API
IP restrictions (optional)

- GOOGLE_CSE_ID (Custom Search Engine ID) This is the CSE Search Engine ID (cx value).

## Steps
1. Create your Custom Search Engine
Go to: https://programmablesearchengine.google.com/controlpanel/create
Under "Sites to Search", add:
Entire Web (recommended)
→ enter: https://*
Click Create.

2. Copy the “Search Engine ID”
After creation, it shows Search Engine ID
Or go to:
https://programmablesearchengine.google.com/controlpanel/all
Open your CSE → Copy Search engine ID (looks like abcd1234efg)
Add to .env:

GOOGLE_CSE_ID=zzzzzzzzzz
