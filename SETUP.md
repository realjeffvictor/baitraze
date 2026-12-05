# Local and hosted setup

## Local development

1. Install Python 3.10+ and Node.js (only needed for the JavaScript syntax check below).
2. From the repository root, copy `.env.example` to `.env`. Leave `DATABASE_URL` unset to use the stable local file at `backend/baitraze.db`.
3. Create and activate a virtual environment, then install the backend requirements:

   ```sh
   cd backend
   python -m venv .venv
   . .venv/bin/activate
   pip install -r requirements.txt
   ```

4. Start the API from `backend/`:

   ```sh
   uvicorn main:app --reload
   ```

5. In another terminal, serve the frontend from the repository root:

   ```sh
   python -m http.server 5500 --directory frontend
   ```

6. Open `http://127.0.0.1:5500/index.html`. The frontend selects `http://127.0.0.1:8000` automatically for localhost. Create an account once, then sign in with that email and password on subsequent visits. The token is stored in browser `localStorage` and remains valid for 30 days by default. To test restoration, sign in, close the browser tab/window, reopen the same local URL in the same browser profile, and confirm the dashboard opens without another sign-in. Signing out or clearing site data removes the saved session.
7. Personal expenses are stored in the same local database and survive backend restarts. Add an expense, stop/restart Uvicorn, and confirm it remains in the dashboard.

## Gemini API key

1. Sign in to [Google AI Studio](https://aistudio.google.com/).
2. Open the API key page at [aistudio.google.com/app/apikey](https://aistudio.google.com/app/apikey), create a key, and copy it.
3. Put the key in the repository-root `.env` as `GEMINI_API_KEY=your-key`. Do not commit `.env` or put this key in frontend code.
4. The backend uses the official `google-genai` Python SDK. It defaults to `gemini-3.8-flash`; set `GEMINI_MODEL` in `.env` to another model available to your AI Studio project if needed. Google model availability, free-tier quotas, and pricing can vary by region and change over time.
5. Sign in locally, add personal expenses and/or project data, and select **Generate** in the Spending insights panel. Without a configured key, the endpoint responds with `503` and the dashboard displays a configuration message.

## Render deployment

1. Attach a persistent PostgreSQL database to the Render service. Set the web service's `DATABASE_URL` to the database's internal connection URL (or an external URL reachable from the service). Do not use SQLite on Render; the application rejects SQLite in production to prevent silent data loss.
2. In the Render web service environment, set `JWT_SECRET_KEY` to a stable, randomly generated secret. For example, generate one locally with `python -c 'import secrets; print(secrets.token_urlsafe(48))'`, then paste it into Render. Do not rotate it casually: existing tokens are signed with that key.
3. Add `GEMINI_API_KEY` from AI Studio to the Render service environment. Optionally set `GEMINI_MODEL`; the default is `gemini-3.8-flash`. Never expose the key in the frontend or commit it.
4. Deploy the service and check `https://YOUR-SERVICE.onrender.com/` returns the API health message. Check `/docs` for the auth, personal-spending, reports, and AI routes. Render runs table creation at startup; connect the persistent database before the first deploy.
5. Open the deployed frontend, create an account once, and verify you can sign in. Add a personal expense, then trigger a new deploy/restart and verify that both the account and expense remain. Close and reopen the same browser profile to verify that the saved token restores the session. Repeat with a second browser profile to confirm its own sign-in works.

## Checks

From the repository root:

```sh
python -m py_compile backend/main.py backend/app/routes/auth.py backend/app/routes/personal_expenses.py backend/app/routes/ai.py
node --check frontend/js/dashboard.js
```

The Gemini route is `GET /ai/insights`; protected personal-spending routes are `GET/POST /personal-expenses`, `PUT/DELETE /personal-expenses/{expense_id}`, and `GET /personal-expenses/summary`. All require `Authorization: Bearer <access_token>`.
