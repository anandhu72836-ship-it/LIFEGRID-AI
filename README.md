# LIFEGRID AI — Emergency Coordination Prototype

A beginner-friendly Flask + SQLite hackathon prototype for recording demo emergency reports, showing transparent rule-based priority hints, and viewing simulated ambulance and hospital listings.

## Important safety notice
This is an educational demonstration only. It is **not** a real emergency dispatch service, medical device, clinical triage system, or source of live ambulance/hospital availability. Demo ambulance/hospital records and phone numbers are fictional. Do not enter real patient information. In a real emergency, contact the official emergency number in your area (in India, 112) directly. Never wait for this website.

## Requirements
- Python 3.10+
- pip
- VS Code (recommended)

## Run on Windows
Open PowerShell in this folder:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

If PowerShell blocks activation, run without activating the environment:

```powershell
python -m pip install --user -r requirements.txt
python app.py
```

Open http://127.0.0.1:5000 in Chrome or Edge. Create your own demo account from Register.

## Features
- Register and sign in (passwords are hashed)
- Emergency report form
- Transparent keyword-based priority hint and risk score
- Incident list and status updates
- Simulated hospital and ambulance listings
- Map-ready API endpoint (`/api/incidents`) for reports with coordinates
- SQLite database auto-created on first run

## Before any deployment
- Replace `app.secret_key` with a long random secret stored in an environment variable.
- Turn off Flask debug mode.
- Add CSRF protection, rate limiting, input validation, secure cookie settings, audit logging and proper access controls.
- Use HTTPS and a privacy/security review.
- Do not connect to real emergency services without formal authorization, validated workflows, and professional oversight.
