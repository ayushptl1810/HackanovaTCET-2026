<div align="center">

# 🪪 Haqq
### *Your Right, Simplified.*

**An AI-powered civic-tech platform that connects Indian citizens to the government welfare schemes they're entitled to — over the web, and over a phone call.**

[![Live Demo](https://img.shields.io/badge/Live%20Demo-haqq--gold.vercel.app-orange?style=for-the-badge)](https://haqq-gold.vercel.app)
![FastAPI](https://img.shields.io/badge/Backend-FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white)
![React](https://img.shields.io/badge/Frontend-React%2019-61DAFB?style=for-the-badge&logo=react&logoColor=black)
![Twilio](https://img.shields.io/badge/Voice-Twilio-F22F46?style=for-the-badge&logo=twilio&logoColor=white)


> **Student hackathon demo, not a government website.** It submits nothing to any government system. Check every result on the official portal. The free backend sleeps when idle, so the first visit can take about a minute.

</div>

---

## 🧭 Why Haqq

India runs thousands of welfare schemes — scholarships, pensions, subsidies, insurance — but the biggest barrier isn't eligibility, it's **discovery**. Citizens don't know what exists, don't know if they qualify, and the ones who need help most (rural users, low-literacy users, people without smartphones) are the ones least served by another web portal.

**Haqq** solves this two ways at once:

1. A modern web app that matches a citizen's profile against scheme data from myScheme using semantic search and an AI eligibility engine.
2. A **telephone hotline** — no app, no internet, no literacy required — where a citizen dials in, picks a language, and either presses digits or *just speaks their problem out loud* to get matched to schemes and the nearest help center. You can try it free in the browser with the [phone line simulator](https://haqq-gold.vercel.app/phone).

---

## 📐 Architecture

```mermaid
flowchart TB
    subgraph CLIENT["🖥️ CLIENT LAYER"]
        WEB["Web App — Citizen / CSC<br/>React 19 · Vite · Tailwind<br/>Face-verification gate · jsPDF"]
        PHONE["Phone Caller — No smartphone<br/>Keypad (DTMF) or speaks<br/>EN · HI · MR · TA · BN"]
    end

    subgraph API["⚙️ API LAYER — FastAPI (Uvicorn)"]
        ROUTES["REST routes + Twilio webhooks (CORS-enabled)<br/>/api/auth · /api/login · /api/citizen · /api/schemes<br/>/api/assistant · /api/voice (TwiML) · /api/digilocker · /api/kyc · /api/locate"]
    end

    subgraph SERVICES["🧩 SERVICE LAYER"]
        AUTH["Auth Service<br/>bcrypt PIN + JWT"]
        ENGINE["Scheme Engine<br/>Semantic search + eligibility rules"]
        AI["AI Assistant & Extractor<br/>Groq LLM chat + rule extraction"]
        VOICE["Voice IVR Service<br/>TwiML state machine + ASR"]
        KYC["Identity & KYC<br/>DigiLocker OAuth (PKCE)"]
        INGEST["Ingestion & Scraper<br/>BeautifulSoup/Selenium + APScheduler"]
        LOCATOR["CSC Locator<br/>Pincode → nearest centre"]
    end

    subgraph DATA["🗄️ DATA LAYER"]
        SQL["SQLite<br/>citizens, saved applications"]
        REDIS["Redis cache (optional)<br/>atomic refresh-swap"]
        JSON["schemes_database.json<br/>scraped + enriched corpus"]
    end

    subgraph EXTERNAL["🌐 EXTERNAL SERVICES"]
        TWILIO["Twilio<br/>Voice"]
        SARVAM["Sarvam<br/>ASR + TTS (regional languages)"]
        GROQ["Groq<br/>LLM inference"]
        DIGILOCKER["DigiLocker / Meripehchaan<br/>OAuth"]
        KYCSANDBOX["Aadhaar / PAN<br/>KYC Sandbox"]
        MYSCHEME["myScheme.gov.in<br/>scraped source"]
    end

    WEB --> ROUTES
    PHONE -. "Twilio Voice webhook" .-> ROUTES

    ROUTES --> AUTH
    ROUTES --> ENGINE
    ROUTES --> AI
    ROUTES --> VOICE
    ROUTES --> KYC

    AUTH --> SQL
    ENGINE --> REDIS
    ENGINE --> JSON
    AI --> SQL
    VOICE --> LOCATOR
    VOICE --> ENGINE
    LOCATOR --> JSON
    INGEST -. "scheduled refresh" .-> JSON
    JSON -. "cache warm" .-> REDIS

    ROUTES -. "webhook / API call" .-> TWILIO
    VOICE -. "ASR + TTS" .-> SARVAM
    AI -. "LLM completion" .-> GROQ
    KYC -. "OAuth flow" .-> DIGILOCKER
    KYC -. "OTP / verify" .-> KYCSANDBOX
    INGEST -. "crawl" .-> MYSCHEME

    classDef client fill:#e0f2fe,stroke:#0284c7,color:#0c4a6e
    classDef api fill:#0f172a,stroke:#f97316,color:#f8fafc
    classDef service fill:#f0fdf4,stroke:#16a34a,color:#14532d
    classDef data fill:#f1f5f9,stroke:#475569,color:#1e293b
    classDef external fill:#fff7ed,stroke:#ea580c,color:#7c2d12

    class WEB,PHONE client
    class ROUTES api
    class AUTH,ENGINE,AI,VOICE,KYC,INGEST,LOCATOR service
    class SQL,REDIS,JSON data
    class TWILIO,SARVAM,GROQ,DIGILOCKER,KYCSANDBOX,MYSCHEME external
```

> Solid arrows = synchronous request/response · Dashed arrows = async jobs or third-party API calls. Note how the **Voice IVR** and **web routes** both flow through the same Scheme Engine and CSC Locator — the phone and web channels never drift out of sync because they share the same core services.

**Stack at a glance:**

| Layer | Technology |
|---|---|
| Frontend | React 19, Vite, Tailwind CSS 4, react-router-dom |
| Backend | FastAPI (Python), Uvicorn |
| Data | SQLite, optional Redis cache |
| Auth | JWT (PyJWT), bcrypt-hashed PINs |
| Voice | Twilio Voice (TwiML), Sarvam ASR/TTS |
| Identity | DigiLocker / Meripehchaan OAuth (PKCE), Aadhaar/PAN KYC sandbox |
| AI | Groq-hosted LLM (assistant + rule extraction), scikit-learn TF-IDF search, optional sentence-transformers |
| Hosting | Vercel (web), Render (API), or one Docker container |
| Scraping/Ingestion | BeautifulSoup, Selenium, APScheduler |

---

## ✨ Core Features

### 🏠 Citizen Web Portal

<img src="readme/landing-page-first-view.png" alt="Landing page" width="100%">

A government-portal-styled landing experience — built to feel official and trustworthy from the first screen, with multi-language support baked in from the start.

<br>

<img src="readme/citizen-dashboard.png" alt="Citizen dashboard" width="100%">

Once registered (mobile number + PIN, bcrypt-hashed, JWT session), citizens land on a personalized dashboard showing their matched schemes, the reasons for each, saved applications, and profile. A one-tap demo login is included.

<br>

### 🔍 Scheme Discovery & Filtering

<img src="readme/find-schemes-by-filters.png" alt="Find schemes by filters" width="100%">

- 170 schemes from the OpenNyAI scrape of myScheme, with an optional scheduled ingestion pipeline (crawl → diff → enrich → cache swap)
- Eligibility criteria read from each scheme's official page for 126 of them; the rest show as "Needs info"
- Match on exact age, gender, yearly income, occupation, state and social group
- Semantic search (TF-IDF, or sentence-transformer embeddings if installed) lets users describe their need in plain language instead of navigating rigid categories

<br>

<img src="readme/know-in-detail-about-schemes.png" alt="Scheme detail view" width="100%">

- An LLM-driven rule extractor converts unstructured scheme text into structured eligibility rules
- An "Explain this scheme" AI action breaks down benefits and eligibility in plain language
- A **relative check** flow lets a user check eligibility on behalf of a family member

<br>

### 🤖 AI Assistant

<img src="readme/AI-assistant-chatbot.png" alt="AI assistant chatbot" width="100%">

A Groq-backed conversational assistant grounded in the citizen's own profile and matched schemes — answers questions, explains jargon, and suggests next steps, with audio transcription support for voice input on the web too.

<br>

### 🧾 Auto-Apply Agent

<img src="readme/auto-apply-agent.png" alt="Auto-apply agent" width="100%">

- Auto-fills scheme application fields from the citizen's verified profile/KYC data
- Generates a polished, branded **PDF application summary** (jsPDF) with a document checklist and verification status
- Saves applications with generated ticket IDs. You still submit them yourself on the official portal

<br>

### 📍 Nearest Help Center Locator

<img src="readme/find-nearest-help-office-based-on-pincode.png" alt="Find nearest help office by pincode" width="100%">

Pincode-based lookup for the nearest **Common Service Centre (CSC)** — the same lookup logic is reused by the voice hotline below, so it works identically whether a citizen is on the website or on a phone call.

<br>

### 📞 Twilio Voice Hotline (IVR) — *No smartphone required*

The feature built specifically for citizens the web app can't reach:

- **Multi-language menu** — English, Hindi, Marathi, Tamil, Bengali — selectable by keypress
- **DTMF-driven eligibility flow** — age, gender, income, and occupation collected via keypad, matched against the live scheme database, and read back with Sarvam text-to-speech (falling back to Twilio's built-in TTS if unavailable)
- **Nearest CSC by pincode** — spoken directly over the call
- **Free-form spoken queries** — the caller simply *describes their problem* after a beep; the recording is transcribed via **Sarvam ASR**, matched with the same semantic search engine used on the web, filtered through the eligibility engine, and the top matches are read back — in the language the caller spoke
- **Registered caller recognition** — a repeat caller is recognized by phone number and skips straight to personalized results

### 🪪 Digital Identity & KYC

- The live demo uses **sample documents**, not real DigiLocker
- **DigiLocker / Meripehchaan OAuth** integration (PKCE-secured) with a pluggable provider architecture — swap between mock, sandbox, and real Meripehchaan providers without touching route code, to pull citizen documents once real credentials are configured
- **Aadhaar OTP generation & verification**, **PAN verification**, and combined Aadhaar–PAN status checks against a sandbox KYC provider (operator-only, needs an active subscription)
- **Face verification gate** on the frontend (`@vladmandic/face-api`) that confirms a face is visible; it does not verify identity

## 🗺️ End-to-End User Flow

```
                     ┌───────────────────────┐
                     │   Citizen has a need   │
                     └───────────┬───────────┘
                                 │
                 ┌───────────────┴────────────────┐
                 │                                 │
          Has smartphone/internet          No smartphone/internet
                 │                                 │
                 ▼                                 ▼
        ┌─────────────────┐              ┌──────────────────────┐
        │   Web Portal     │              │   Dial the hotline    │
        │  (React + Vite)  │              │   (Twilio Voice IVR)  │
        └────────┬─────────┘              └───────────┬──────────┘
                 │                                     │
     Register / Login (JWT + bcrypt PIN)      Select language (keypress)
                 │                                     │
     Filter or semantically search schemes    Answer via keypad OR just speak
                 │                                     │
     AI explains + eligibility engine          Sarvam ASR → semantic search
        evaluates structured rules                → eligibility engine
                 │                                     │
     Auto-fill application + generate PDF      Results read back via
                 │                              Sarvam/Twilio TTS
     Save application → ticket ID                      │
                 │                            Nearest CSC read out loud
     Submit on the official portal                      │
                 │                                     ▼
                                         Citizen visits nearest CSC in person
                 │                        or continues on the web later
                 ▼
        See it on the dashboard  
```

---

## 🔧 Notable Engineering Details

- **Atomic cache refresh** — scheme data can be re-scraped on a schedule (APScheduler, off by default), then swapped into the cache atomically so searches never see a half-updated dataset
- **Pluggable identity providers** — DigiLocker integration is written against an abstract provider interface, so mock/sandbox/production backends are interchangeable via config, not code changes
- **Shared logic across channels** — the CSC locator and scheme-matching services are called identically from the REST API and the Twilio voice webhooks, so the web and phone experiences never drift apart
- **Language-aware everywhere** — the same 5-language set spans the web UI, the AI assistant, and the IVR menus/TTS

---

## 🚀 Local Setup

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

## 📦 Deploy

One container serves the API and the web app.

```bash
docker build -t haqq .
docker run -p 8000:8000 --env-file backend/.env haqq
```

## 🔑 Settings (`backend/.env`)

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

---

<div align="center">

**🌐 Live at [haqq-gold.vercel.app](https://haqq-gold.vercel.app)**

</div>
