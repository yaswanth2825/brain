# Smart Recruitment Chatbot (Prototype)

Lightweight prototype for automated initial candidate screening.

Quick start

1. Create a Python virtualenv and install dependencies:

```bash
python -m venv .venv
source .venv/Scripts/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

2. Run the server:

```bash
uvicorn backend.main:app --reload
```

3. Open http://127.0.0.1:8000/ in your browser.

## Deployment

This project can be deployed to platforms like Heroku, Railway, or Fly.io.

### Heroku

1. Install the Heroku CLI and log in.
2. Create the app:

```bash
heroku create
```

3. Push the code:

```bash
git push heroku main
```

4. Set environment variables:

```bash
heroku config:set OPENAI_API_KEY=sk-... ADMIN_USER=admin ADMIN_PASS=s3cret
```

5. Open the app:

```bash
heroku open
```

### Streamlit Deployment

This repo now includes a Streamlit app entrypoint at `streamlit_app.py`.

1. Install dependencies:

```bash
pip install -r requirements.txt
```

2. Run locally:

```bash
streamlit run streamlit_app.py
```

3. Deploy to Streamlit Community Cloud:

- Create a GitHub repo from this project.
- Add Streamlit Community Cloud to your GitHub account.
- Connect the repo and choose `streamlit_app.py` as the main file.
- Set app secrets for `OPENAI_API_KEY`, `ADMIN_USER`, and `ADMIN_PASS` in the Streamlit Cloud dashboard.

### Railway / Other Python hosts

- Use `requirements.txt` to install dependencies.
- Use `Procfile` to start the app:

```bash
web: uvicorn backend.main:app --host 0.0.0.0 --port $PORT
```

- Set environment variables for `OPENAI_API_KEY`, `ADMIN_USER`, and `ADMIN_PASS`.

Optional: enable LLM-based scoring

1. Set `OPENAI_API_KEY` in your environment and (optionally) `OPENAI_MODEL`.
2. Set admin credentials `ADMIN_USER` and `ADMIN_PASS` to protect admin endpoints.

Example (Windows PowerShell):

```powershell
$env:OPENAI_API_KEY = 'sk-...'
$env:ADMIN_USER = 'admin'
$env:ADMIN_PASS = 's3cret'
```

Admin endpoints:
- `/admin/candidates` — protected list of candidates
- `/admin/export` — download CSV of submissions

Conversational chat
- The prototype exposes a `/chat` endpoint that forwards messages to the configured LLM.
- From the UI, use the chat box on the homepage to ask screening-related questions or get help drafting messages.

If `OPENAI_API_KEY` is not set, the `/chat` endpoint will return a helpful message explaining how to enable it.

What this prototype does
- Presents a small set of screening questions
- Uses simple rule-based scoring and keyword matching
- Stores candidate responses in a local SQLite DB (`data.db`)
- Shows submitted candidates in the UI

Next steps
- Replace rule-based scoring with an LLM for richer summaries
- Add authentication and an admin dashboard
- Add CSV export and interview scheduling integration
