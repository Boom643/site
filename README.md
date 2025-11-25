# Solapur Health Connect — Flask Starter

This is a starter Flask project scaffold for a Hospital Management & Appointment Booking site.

## What is included
- Flask app with models: User, Hospital, DoctorProfile, Appointment (SQLite)
- Sample hospitals preloaded via `flask initdb`
- Basic templates (Bootstrap) and static assets
- Simple booking flow (patient requests appointment; doctor/admin can update status via DB)

## Quick start (Linux / WSL / macOS)
1. Create venv:
   python -m venv venv
   source venv/bin/activate
2. Install:
   pip install -r requirements.txt
3. Initialize DB and sample data:
   flask --app app initdb
4. Run:
   flask --app app run

## Notes
- This is a starter scaffold for development/testing. For production:
  - Use MySQL or other RDBMS (we included `config.py` with SQLite for convenience).
  - Change SECRET_KEY in config.py.
  - Add email/SMS integrations, robust auth, validations, and admin UI.
