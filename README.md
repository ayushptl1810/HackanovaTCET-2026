# Haqq: Your Right, Simplified

Haqq helps people in India find government welfare schemes they may qualify for, on the web and over an ordinary phone call.

**This is a student hackathon demo. It is not a government website and it submits nothing to any government system.** Check every result on the official portal.

## What works

**Web**
- Scheme browser with filters, scheme detail, plain-language explanation with read-aloud
- Eligibility check without an account, including for a family member
- Login with mobile number and PIN, plus a one-tap demo account
- Dashboard with matched schemes and reasons, plain-language search, life-event shortcuts
- Auto-fill of an application form with PDF download, and a personal list of saved schemes
- Chat assistant, help-centre lookup by pincode, five languages

**Phone (Twilio)**
- Language menu, keypad eligibility check, help centres by pincode, speak-your-need search
- Returning callers log in with their PIN; new callers can set one
- A **phone line simulator** at `/phone` runs the same menus in the browser, free

## Demo-only and not built

| Part | Status |
|---|---|
| DigiLocker | Sample documents only |
| Face check | Confirms a face is visible; it does not verify identity |
| Applications | Saved to your list; you submit them yourself |
| Scheme data | 170 schemes from the OpenNyAI scrape of myScheme; 131 have eligibility rules |
| Eligibility | Coarse. Schemes for a specific group show as "Needs info" |
| Aadhaar/PAN KYC | Operator-only; needs an active Sandbox subscription |

## Run locally

```bash
cd backend
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
python scraper/ingest_openny_dataset.py   # builds data/schemes_database.json
python scraper/backfill_rules.py
uvicorn main:app --reload                 # port 8000

cd ../frontend
npm install
npm run dev                               # http://localhost:5173
```

Eligibility criteria are read from each scheme's official page into `backend/data/scheme_criteria.json`. After adding schemes, run `python scraper/enrich_criteria.py` from `backend/` (needs `GROQ_API_KEY` and Chrome; it resumes where it stopped).

Tests (no keys or network): `pip install httpx && python tests/test_api.py` from `backend/`.

## Deploy

One container serves the API and the web app.

```bash
docker build -t haqq .
docker run -p 8000:8000 --env-file backend/.env haqq
```

## Settings (`backend/.env`)

| Variable | Needed for |
|---|---|
| `JWT_SECRET`, `PHONE_HMAC_SECRET` | Required in production |
| `ADMIN_TOKEN` | Scraper, ingest, cache and KYC endpoints (header `X-Admin-Token`) |
| `PUBLIC_BASE_URL` | Your public `https://` address, to verify Twilio requests |
| `TWILIO_ACCOUNT_SID`, `TWILIO_AUTH_TOKEN`, `TWILIO_PHONE_NUMBER` | Phone line |
| `SARVAM_API_KEY` | Speech on real calls |
| `GROQ_API_KEY` | Full chat answers (there is a simple fallback without it) |
| `CORS_ORIGINS` | Only if the frontend is hosted separately |

To connect a Twilio number, set its voice webhook to `POST {PUBLIC_BASE_URL}/api/voice/incoming`.

The database is a local SQLite file. Set `HAQSE_DB_PATH` to a mounted volume to keep accounts across restarts.
