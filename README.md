# Nova AI — Gemini-powered assistant website

A starter AI chat website built with Streamlit and Google's official Gemini Python SDK.

## Included
- Chat interface with conversation context
- Streaming answers
- Image and PDF attachments for multimodal questions
- Model selector
- Download conversation as a text file
- Dark interface and prompt starters

This is a practical starter, not a complete copy of every Gemini product feature. It does not include Google's private Gemini infrastructure, account sync, live web search, voice mode, or all advanced tools.

## 1. Get a Gemini API key
1. Open https://aistudio.google.com/apikey
2. Sign in and create an API key.
3. Check the model availability and quotas shown for your project in Google AI Studio.

A free tier may be available for selected models, subject to Google's current terms, region, model availability and rate limits. API usage is not guaranteed to remain free.

## 2. Run on your computer
Install Python 3.10 or newer, then in this folder run:

```bash
pip install -r requirements.txt
streamlit run app.py
```

Paste your key into the API key field in the left sidebar.

## 3. Publish online for free with Streamlit Community Cloud
1. Create a GitHub account at https://github.com/
2. Create a new repository and upload `app.py`, `requirements.txt`, and `README.md`.
3. Open https://share.streamlit.io/ and sign in with GitHub.
4. Choose your repository, branch `main`, and file `app.py`.
5. In the deployment's **Advanced settings → Secrets**, add:

```toml
GEMINI_API_KEY = "paste-your-key-here"
```

6. Deploy. Streamlit will provide a public `*.streamlit.app` website URL.

**Important:** Never put your API key directly in `app.py` or commit it to GitHub. If your app is public, anyone may be able to use its Gemini quota through your app. Consider adding authentication or usage controls before sharing widely.

## Files
- `app.py` — website application
- `requirements.txt` — Python dependencies
- `.gitignore` — prevents local secrets from being uploaded
- `.streamlit/secrets.toml.example` — example local secret configuration

## Notes
- Uploaded files are sent to Google's Gemini API as part of the request.
- Conversation history is held in the app's session memory and is not a permanent account-based chat archive.
- Streamlit Community Cloud is free for eligible apps, but platform limits and policies can change.
