# CyberRAT – Cybersecurity Risk Assessment Tool for Irish SMEs

**Securing Irish SMEs: A Data-Driven Cybersecurity Risk Assessment Framework and Web-Based Self-Assessment Tool**

| | |
|---|---|
| **Student Name** | Syed Mubashir Ahmed Hashmi |
| **Student ID** | 20089221 |
| **Programme** | MSc Information Systems with Computing |
| **College** | Dublin Business School |
| **Module** | Applied Research Project (Dissertation) |
| **Supervisor** | Dr. Jagadeeswaran Thangaraj |
| **Date** | January 2027 |

**Live Demo:** https://cyberrat-frontend.onrender.com

**Backend health check:** https://cyberrat-backend.onrender.com/api/health

> **Note:** The app runs on Render's free plan, so the server goes to sleep when nobody is using it. The first visit can take 30–60 seconds while it wakes up. After that, everything is fast.

**GitHub Repository:** https://github.com/smubashir99/CyberRAT

---

## Table of Contents

| Section | Title |
|---|---|
| 1 | Introduction |
| 2 | The Problem |
| 3 | The CRAF Framework |
| 4 | Features |
| 5 | System Architecture |
| 6 | Database Design |
| 7 | Security |
| 8 | API Endpoints |
| 9 | Testing |
| 10 | Tools & Technologies |
| 11 | Deployment on Render |
| 12 | Challenges & How I Fixed Them |
| 13 | Use of AI and External Resources |
| 14 | Future Improvements |
| 15 | How to Run the Project |
| 16 | Project Structure |

---

## 1. Introduction

CyberRAT is a web application I built for my MSc dissertation. It helps small and medium-sized businesses (SMEs) in Ireland check how well they are protected against cyber attacks.

The business owner answers **10 simple questions** about their security, such as backups, MFA, staff training and software updates. This takes less than 10 minutes and needs no security knowledge. CyberRAT then gives them:

- a **risk score out of 10**
- a **risk band** (Low, Medium, High or Critical)
- a score for each **NIST Cybersecurity Framework** function
- a comparison with **other Irish businesses in the same sector**
- a **prioritised list of recommendations**, most important first
- a **PDF report** they can download and keep

The scoring is based on a framework I designed called **CRAF** (Cybersecurity Risk Assessment Framework). Its weights come from real Irish data (MTU/NCSC 2025, 894 SMEs) and Eurostat 2024, not from guesswork.

**Tech stack in short**

- **Frontend:** React 19
- **Backend:** Python Flask REST API
- **Database:** SQLite (local) and PostgreSQL (online)
- **Testing:** unittest (backend) and Jest (frontend), 45 tests in total
- **Deployment:** Render (database, backend and frontend from one `render.yaml` file)

---

## 2. The Problem

SMEs are **99.8%** of all businesses in Ireland and employ around 2.29 million people, but many of them are not well protected:

- When the MTU/NCSC 2025 sector scores are put into CRAF, **no Irish sector reaches the Medium band**.
- Eurostat 2024 shows that only **57%** of Irish SMEs use at least three ICT security measures, compared with **76%** across the EU-27.
- Only **12%** of Irish SMEs have a written cybersecurity policy, and only **26%** have automated backups.
- Most small businesses have **no IT staff**, so they don't know where to start.
- Professional security audits are expensive, and most free online checklists are generic and not based on Irish data.
- The new EU **NIS2** directive is raising the bar for security, and many SMEs in supply chains will be affected.

### Why an information system is needed

- To give SMEs a **free, quick and simple** way to measure their cyber risk
- To base the score on **real Irish data**, not on opinions
- To tell owners **what to fix first**, in plain language
- To let them **track progress** over time and compare themselves with their sector

---

## 3. The CRAF Framework

CRAF uses 10 security controls. Each control has a weight based on how important it is (its risk impact in the dataset).

| ID | Control | NIST CSF | Irish adoption | Weight |
|---|---|---|---|---|
| C1 | Automated data backup | Recover | 26% | 10 |
| C2 | Multi-factor authentication (MFA) | Protect | 39% | 10 |
| C3 | Cyber incident response plan | Respond | 22% | 10 |
| C4 | Cybersecurity awareness training | Protect | 26% | 9 |
| C5 | Business continuity plan | Recover | 35% | 9 |
| C6 | Password policy (12+ characters) | Protect | 38% | 8 |
| C7 | Documented cybersecurity policy | Identify | 12% | 9 |
| C8 | Network security controls | Protect (and Detect) | 30% | 9 |
| C9 | Automatic software updates | Protect | 39% | 8 |
| C10 | VPN for remote access | Protect | 24% | 7 |
| | **Total** | | | **89** |

### How the score is calculated

Each question has 5 answer options:

- Options 1–2 → **0** (not in place)
- Option 3 → **0.5** (partly in place)
- Options 4–5 → **1** (in place)

```
Overall Score = ( sum of (answer value × weight) / 89 ) × 10
```

### Risk bands

| Band | Score | Meaning |
|---|---|---|
| 🟢 Low | 8.0 – 10.0 | Strong – maintain and monitor |
| 🟡 Medium | 6.0 – 7.99 | Adequate – some improvements needed |
| 🟠 High | 4.0 – 5.99 | Major gaps – fix in order of priority |
| 🔴 Critical | 0.0 – 3.99 | Severe gaps – act now |

### Business rules

- **BR01 – Fixed, published weights:** The same answers always give the same score. There is no hidden logic.
- **BR02 – Detect has no weight:** The NIST "Detect" score comes from the C8 answer, but it does not change the overall score.
- **BR03 – Recommendations by priority:** Missing controls get a **CRITICAL** recommendation and partial controls get **IMPROVE**, sorted by weight. If everything is in place, the user gets one **MAINTAIN** message.
- **BR04 – Role-based access:** Admins see everything, analysts see only their own assessments, and viewers can only look.
- **BR05 – No admin self-sign-up:** New users can sign up only as analyst or viewer.
- **BR06 – Encrypted answers:** Assessment answers are always stored encrypted. Scores are stored as plain numbers so the dashboard can show them.

### Checking the weights (sensitivity analysis)

Because the weights are a judgement, I tested them on **all 59,049 possible answer combinations**:

- Changing any one weight by ±1 kept the same risk band in **97.1%** of cases.
- Random changes of ±20% to all weights kept the same band in **93.8%** of cases.

So the results do not depend on one exact weight. The script is in `analysis/sensitivity.py`.

---

## 4. Features

### Core features

**Two-step login (2FA)**
- Log in with email and password, then enter a **6-digit code sent by email**
- The code expires in 10 minutes and works only once
- The account locks for 30 minutes after 5 wrong passwords

**Sign-up and password recovery**
- Self-registration with a live password-strength check
- "Forgot password" sends a reset link by email (valid for 1 hour)

**Assessment**
- Enter the organisation's details (name, sector, size)
- One screen per question (C1–C10), with the Irish adoption rate shown for each control
- Review all answers before submitting

**Results**
- Overall score, risk band and colour
- Comparison with the sector average and the Irish SME average
- Radar chart of the NIST CSF function scores
- Prioritised recommendations
- **Download a PDF report**

**Dashboard**
- Total assessments, average scores, risk distribution, trends and recent assessments

**History**
- All past assessments with filters
- Company progress over time, so you can see whether the score is improving

**Benchmark**
- Your score compared with all **11 MTU/NCSC sector averages**

### Extra features

**Café Bríd case study**
- A fictional Dublin café assessed three times: baseline (**3.93**, Critical), after cheap quick wins (**6.07**, Medium), and with all controls in place (**10**, Low)
- It can be run against the live backend to show the whole system working

**Crypto demo**
- A step-by-step demo of the **ECDH key exchange** and **AES-256-GCM encryption** used to protect answers

**Admin pages**
- User management (add, edit, change role, delete)
- Audit log of every security event: who did what, when, and from which IP

**Profile**
- Change name and password

### User roles

| Role | What they can do |
|---|---|
| **Admin** | Everything: manage users, see all assessments, statistics and the audit log |
| **Analyst** | Submit assessments and see their own results, history and PDFs |
| **Viewer** | Can only look; cannot submit assessments or manage users |

---

## 5. System Architecture

CyberRAT has three tiers:

```
Browser (React app)
      │  JSON over HTTPS + JWT token
      ▼
Flask REST API (Gunicorn)
      │  SQLAlchemy ORM
      ▼
Database (SQLite locally / PostgreSQL on Render)
```

- The frontend **never talks to the database directly**. Everything goes through the API.
- Every protected request carries a **JWT access token** in the `Authorization` header.
- The Axios client **refreshes the token automatically** when it expires.

### Backend layers

| Layer | Folder | What it does |
|---|---|---|
| Routes | `app/routes/` | Receive requests and check input (`auth`, `assessment`, `results`, `crypto`, `export`) |
| Middleware | `app/middleware/rbac.py` | Checks the user's role before each request |
| Services | `app/services/` | Business logic: scoring, encryption, audit logging, email |
| Models | `app/models/` | Database tables |

The scoring engine (`scoring.py`) is separate from everything else. It always returns the same result for the same answers, which makes it easy to test.

### Request flow (example: submitting an assessment)

1. The user answers the 10 questions and clicks **Submit**.
2. React sends `POST /api/assessment/submit` with the answers and the JWT.
3. Flask checks the token and the user's role.
4. `scoring.py` calculates the score, band, function scores and recommendations.
5. The answers are encrypted with AES-256-GCM and saved with the results.
6. An audit log entry is written.
7. The result is returned as JSON and React shows the Results page.

---

## 6. Database Design

There are 4 tables:

| Table | What it stores |
|---|---|
| `user` | Name, email, role, **bcrypt password hash**, lockout fields, hashed reset token |
| `assessment` | Company details, **encrypted answers**, score, band, function scores, recommendations |
| `otp_code` | **Hash** of each one-time code, its expiry time and whether it was used |
| `audit_log` | Security events: user, action, IP address and time |

**Relationships**

- A user has many assessments (one-to-many).
- A user has many OTP codes (one-to-many).
- A user has many audit log entries (one-to-many). Audit rows are **kept even if the user is deleted**.

No password, OTP or reset token is ever stored in plain text.

---

## 7. Security

Because CyberRAT stores information about a company's weak points, it uses the same controls that CRAF asks SMEs about:

| Control | How it is done in CyberRAT | CRAF link |
|---|---|---|
| Two-factor login | Password + 6-digit email OTP (hashed, 10-minute expiry, single use) | C2 MFA |
| Password policy | At least 8 characters with upper case, number and symbol; bcrypt cost 12 | C6 |
| Brute-force protection | 30-minute lockout after 5 wrong passwords; rate limits (login 5 per minute) | C2, C6 |
| Access control | 3 roles checked on every endpoint; users see only their own data | C7 |
| Encryption | AES-256-GCM for stored answers; ECDH P-256 key exchange; HTTPS online | NIS2 |
| Audit trail | Every login, change, view and download logged with time and IP | Detect, C3 |
| Secrets | Keys and passwords kept in environment variables, never in Git | C7 |

Other protections:

- The same error message is shown for a wrong email or a wrong password, so attackers cannot find out which accounts exist.
- SQLAlchemy uses parameterised queries, which prevents SQL injection.
- Online, the backend accepts requests only from the CyberRAT frontend address (CORS).

---

## 8. API Endpoints

There are 27 endpoints plus a health check.

| Method | Route | Who can use it |
|---|---|---|
| POST | `/api/auth/signup` | Public (analyst or viewer only) |
| POST | `/api/auth/login` | Public – step 1, sends the OTP |
| POST | `/api/auth/verify-otp` | Public – step 2, returns the tokens |
| POST | `/api/auth/refresh` | Refresh token |
| GET | `/api/auth/me` | Logged in |
| PATCH | `/api/auth/profile` | Logged in |
| POST | `/api/auth/change-password` | Logged in |
| POST | `/api/auth/logout` | Logged in |
| POST | `/api/auth/forgot-password` | Public |
| POST | `/api/auth/reset-password` | Public, with a valid token |
| POST | `/api/auth/register` | Admin |
| GET | `/api/auth/users` | Admin |
| PUT | `/api/auth/users/<id>` | Admin |
| DELETE | `/api/auth/users/<id>` | Admin |
| POST | `/api/assessment/submit` | Analyst, admin |
| GET | `/api/assessment/list` | Own (admin: all) |
| DELETE | `/api/assessment/<id>` | Owner or admin |
| GET | `/api/results/<id>` | Owner or admin |
| PUT | `/api/results/<id>` | Owner or admin (details only) |
| DELETE | `/api/results/<id>` | Owner or admin |
| GET | `/api/results/all` | Own (admin: all) |
| GET | `/api/results/stats` | Admin |
| GET | `/api/results/audit` | Admin |
| GET | `/api/results/company-history` | Own (admin: all) |
| GET | `/api/crypto/server-key` | Public (public key only) |
| POST | `/api/crypto/exchange` | Logged in |
| GET | `/api/export/assessment/<id>/pdf` | Owner or admin |
| GET | `/api/health` | Public |

---

## 9. Testing

There are **45 automated tests**, and all of them pass:

| Level | Tests | What is checked |
|---|---|---|
| Unit – scoring engine | 15 | Weights add up to 89; all "No" = 0 and all "Yes" = 10; worked example; risk band boundaries (3.99, 4.0, 5.99, 6.0 …); NIST function scores; Detect from C8; recommendations |
| Integration – API | 22 | Two-step login; wrong password and wrong OTP refused; OTP works only once; 401 without a token; weak password rejected; no admin self-sign-up; lockout after 5 failures; role checks; answers encrypted; PDF export; audit log kept after user deletion |
| Frontend | 8 | Route guards; role-based pages; login form leads to the OTP step |

The backend tests use a temporary database, so they never touch real data or send real emails.

To check that the tests can really catch bugs, I put two old bugs back into the code on purpose: the Detect score always being 0, and audit rows being deleted with their user. The tests failed, which shows they work.

### Running the tests

```bash
# Backend (37 tests)
cd backend
python -m unittest discover -s tests -v

# Frontend (8 tests)
cd frontend
npm test -- --watchAll=false
```

---

## 10. Tools & Technologies

### Frontend

| Tool | Version | Purpose |
|---|---|---|
| React | 19 | Single-page application |
| React Router | 7 | Pages and route guards for roles |
| Recharts | 3 | Radar, bar and line charts |
| Axios | 1 | API calls, adds and refreshes the JWT automatically |

### Backend

| Tool | Version | Purpose |
|---|---|---|
| Python | 3.12 (Render) | Server-side language |
| Flask | 3.0 | REST API framework |
| Flask-SQLAlchemy / SQLAlchemy | 3.1 / 2.0 | Database ORM; same code for SQLite and PostgreSQL |
| Flask-JWT-Extended | 4.6 | Access and refresh tokens |
| bcrypt | 4.2 | Password hashing |
| cryptography | 43 | ECDH P-256, HKDF-SHA256, AES-256-GCM |
| Flask-Limiter | 3.8 | Rate limiting |
| Flask-CORS | 4.0 | Allows requests from the frontend |
| ReportLab | 4.2 | PDF reports |
| Brevo API / Flask-Mail | – | OTP and password-reset emails |
| Gunicorn | 22 | Production server on Render |

### Database

| Tool | Where | Purpose |
|---|---|---|
| SQLite | Local laptop | No set-up needed for development |
| PostgreSQL | Render | Managed database online |

### Data analysis

| Tool | Purpose |
|---|---|
| pandas | Eurostat comparison script |
| Python | Sensitivity analysis on all 59,049 answer combinations |

### Development tools

| Tool | Purpose |
|---|---|
| VS Code | Code editor |
| Git and GitHub | Version control, step-by-step commits |
| Render | Cloud deployment |
| Brevo | Email delivery (OTP) |
| Overleaf | Writing the dissertation report |

---

## 11. Deployment on Render

The whole system is deployed on **Render** in the Frankfurt (EU) region, which is the closest to Dublin. Everything is described in one file, `render.yaml` (a Render "Blueprint"). It creates three parts:

| Part | Type | What it does |
|---|---|---|
| `cyberrat-db` | PostgreSQL | Stores users, assessments, OTP codes and audit logs |
| `cyberrat-backend` | Python web service | Runs the Flask API with Gunicorn |
| `cyberrat-frontend` | Static site | The React app, built with `npm run build` |

**Live URLs**

- Frontend: https://cyberrat-frontend.onrender.com
- Backend health check: https://cyberrat-backend.onrender.com/api/health

### Settings

| Setting | Value |
|---|---|
| Platform | Render (free plan) |
| Region | Frankfurt (EU) |
| Backend build | `pip install -r requirements.txt` |
| Backend start | `gunicorn "app:create_app('production')" --workers 1 --threads 4` |
| Frontend build | `npm install && npm run build` |
| Health check | `/api/health` |

### How secrets are handled

- `SECRET_KEY` and `JWT_SECRET_KEY` are generated by Render automatically.
- The database address is connected to the backend automatically.
- The Brevo API key, sender email and admin passwords are typed into the Render dashboard as **secret values**. They are never in the code or in GitHub.
- `MAIL_DEBUG_MODE` is `false` online, so OTP codes are sent only by email and never shown on screen.

Every new push to the `main` branch on GitHub is deployed automatically.

### Important notes about the free plan

- The server sleeps after about 15 minutes with no visitors. The first request after that can take up to a minute.
- Render's free plan **blocks email (SMTP) ports**, so Gmail SMTP does not work online. That is why emails are sent through the **Brevo HTTPS API**.
- The free PostgreSQL database expires after 30 days and has to be created again.

---

## 12. Challenges & How I Fixed Them

**1. Email (OTP) not working online**
- Locally, OTP emails were sent with Gmail SMTP.
- On Render, the free plan blocks SMTP ports, so no email was sent.
- **Fix:** I wrote `email_service.py`. It sends email through the **Brevo HTTPS API** when an API key is set, and falls back to SMTP otherwise. It now works both locally and online.

**2. Gunicorn could not find the app on Render**
- The first deploy failed with: `Failed to find attribute 'app' in 'app'`.
- The backend has both a file `app.py` and a folder `app/`. Python loaded the folder instead of the file.
- **Fix:** I changed the start command to call the app factory directly: `gunicorn "app:create_app('production')"`.

**3. Users being logged out after a short time online**
- On Render, the site worked at first, but after a while the browser showed CORS errors and the user was logged out.
- **Cause:** On Render, every request comes through Render's proxy, so all users looked like the **same IP**. The rate limit also counted Render's health check (every 5 seconds) and the browser's CORS preflight requests. The limit filled up, the health check got `429`, and Render restarted the server.
- **Fix:** In `extensions.py`, the rate limiter now uses the real client IP from the `X-Forwarded-For` header and skips the health check and `OPTIONS` requests. The strict login limits are still in place.

**4. Wrong API URL (`/api/api`) – found before deploying**
- In the first version of `render.yaml`, `REACT_APP_API_URL` ended with `/api`, but `api.js` already adds `/api` to every call. The URL would have become `/api/api/...` and returned 404.
- **Fix:** I removed `/api` from the end of the URL in `render.yaml`.

**5. Choosing one Gunicorn worker**
- The ECDH server key and the rate-limit counters are kept in memory. With 2 workers, one request could reach one process and the next request the other process, and the crypto demo would fail.
- **Decision:** I run **1 worker with 4 threads**, so all requests reach the same process and several users can still be served at the same time.

**6. PostgreSQL driver and Python 3.14**
- `psycopg2` does not support Python 3.14.
- **Fix:** I made the dependency conditional: `psycopg2` below 3.14 and `psycopg` 3 from 3.14. `config.py` changes the database URL to match.

**7. Bugs found in the code review**
- After the backend was finished, I reviewed it against its documentation and good security practice. I found and fixed six defects. They are listed in the Code Review section of the dissertation.

---

## 13. Use of AI and External Resources

### AI usage

This project was developed with the help of **Claude (Anthropic)** as a co-pilot tool, in line with the DBS Generative AI guidelines. Its use was discussed with my supervisor.

**What AI was used for**

- Reviewing backend and frontend code and suggesting security fixes (CORS, audit-log retention, encryption key management)
- Moving email to the Brevo API for Render
- Writing automated tests
- Planning step-by-step GitHub commits
- Python scripts for the Eurostat comparison, the sensitivity analysis and the charts
- Help with the Render deployment problems
- Formatting and wording help for the report and this README

**How AI output was used**

- All AI-suggested code was reviewed, run locally and tested before I committed it.
- The 45 automated tests check the code.
- All numbers and references in the report were checked against the original sources.
- The research idea, the CRAF framework design, the criteria, the system design and the evaluation are my own work. I can explain and defend every part of the project.

Full details are in the GenAI Declaration (Appendix A) of the dissertation.

### Data sources

| Source | What it provided |
|---|---|
| MTU/NCSC – SME Cyber Resilience: State of the Sector 2025 | Irish adoption rates for each control (894 SMEs) and the 11 sector scores |
| Eurostat 2024 – ICT security in enterprises | Ireland vs EU-27 comparison |
| NIST Cybersecurity Framework | The five functions (Identify, Protect, Detect, Respond, Recover) |
| EU NIS2 Directive (2022/2555), Article 21 | Security measures that CRAF covers (70% coverage) |
| ENISA Threat Landscape 2024, Hiscox 2024, NCSC Annual Report 2023 | Background on threats to SMEs |

### Libraries and licences

| Resource | Licence |
|---|---|
| React, React Router, Axios, Recharts | MIT |
| Flask, Werkzeug | BSD-3-Clause |
| Flask-CORS, Flask-JWT-Extended, Flask-Limiter, SQLAlchemy, Gunicorn | MIT |
| cryptography | Apache 2.0 / BSD |
| bcrypt | Apache 2.0 |
| ReportLab | BSD |
| PostgreSQL | PostgreSQL Licence |
| SQLite | Public Domain |
| Brevo, Render | Free tier services |

---

## 14. Future Improvements

**Framework**
- Validate the weights with real Irish SMEs and security experts
- Add a real "Detect" control question once Irish data is available
- Add sector-specific questions (for example for healthcare or finance)

**Security**
- Use an authenticator app (TOTP) as well as email OTP
- Store the encryption key in a key vault instead of an environment variable
- Use Redis for the rate limiter so it works across several servers

**Technical**
- Move to a paid Render plan so the server never sleeps and the database does not expire
- Add multi-language support (Irish and other EU languages)
- Add email reminders to re-assess every 6 months

---

## 15. How to Run the Project

### Prerequisites

- Python 3.11 or higher
- Node.js 18 or higher and npm
- Git

### 1. Clone the repository

```bash
git clone https://github.com/smubashir99/CyberRAT.git
cd CyberRAT
```

### 2. Start the backend

```bash
cd backend
pip install -r requirements.txt
```

Copy `.env.example` to `.env`. For local testing you can set `MAIL_DEBUG_MODE=true`: the OTP code is then printed in the backend terminal instead of being emailed. To receive real emails locally, set `MAIL_DEBUG_MODE=false` and add your Brevo API key or Gmail SMTP details in `.env`.

```bash
python app.py
```

The backend runs on **http://localhost:5000**. It creates the SQLite database and the default admin and analyst accounts automatically on first start. The default local accounts are set in `config.py` and can be changed in `.env`.

### 3. Start the frontend

Open a second terminal:

```bash
cd frontend
npm install
npm start
```

The frontend opens on **http://localhost:3000**.

### 4. Run the tests

```bash
cd backend
python -m unittest discover -s tests -v

cd ../frontend
npm test -- --watchAll=false
```

### 5. Run the analysis scripts

The dataset `CRAF_Master_Dataset_v1.xlsx` is submitted on Moodle with the dissertation.

```bash
cd analysis
python eurostat_compare.py CRAF_Master_Dataset_v1.xlsx
python sensitivity.py
```

### Live demo

No set-up is needed. Just open:

**https://cyberrat-frontend.onrender.com**

You can create your own account with **Sign up**. A real email address is needed, because the login code is sent by email.

> First visit may take 30–60 seconds if the server is asleep.

---

## 16. Project Structure

```
CyberRAT/
├── backend/
│   ├── app.py                     # Entry point
│   ├── config.py                  # Settings for development, testing and production
│   ├── requirements.txt
│   ├── .env.example               # Example environment variables (no secrets)
│   ├── app/
│   │   ├── __init__.py            # App factory: extensions, CORS, routes, tables, seed users
│   │   ├── extensions.py          # Database, JWT, rate limiter, mail
│   │   ├── models/                # user, assessment, otp, audit_log
│   │   ├── middleware/rbac.py     # Role checks
│   │   ├── services/
│   │   │   ├── scoring.py         # CRAF scoring engine
│   │   │   ├── crypto.py          # ECDH, HKDF, AES-256-GCM
│   │   │   ├── email_service.py   # Brevo API or SMTP
│   │   │   └── audit.py           # Audit logging
│   │   └── routes/                # auth, assessment, results, crypto, export
│   └── tests/                     # 37 unit and integration tests
├── frontend/
│   ├── src/
│   │   ├── pages/                 # 14 pages
│   │   ├── components/            # Layout, recommendations panel
│   │   ├── context/AuthContext.js # Login state
│   │   ├── services/api.js        # Axios client with token refresh
│   │   ├── data/mtuBenchmarks.js  # MTU/NCSC sector benchmarks
│   │   └── App.test.js            # 8 frontend tests
│   └── package.json
├── analysis/
│   ├── eurostat_compare.py        # Ireland vs EU-27
│   └── sensitivity.py             # Weight sensitivity analysis
├── render.yaml                    # Render Blueprint (database + backend + frontend)
└── README.md
```

---

*Syed Mubashir Ahmed Hashmi (20089221) – MSc Information Systems with Computing, Dublin Business School*
