# FlexiSlot – Smart Delivery Time Selection and Scheduling System

## Database setup (once)
Install MySQL 8. In `backend`, copy `.env.example` to `.env`, set your password, then:

    pip install -r requirements.txt
    python init_db.py

## Demo data and dispatch (Phase 4)
Set `ADMIN_KEY` in `.env`, then `python init_db.py` again (adds the PIN location table) and `python seed_demo.py 40`. Open the Dispatch page and enter the key and tomorrow's date.

## Run: two terminals
Terminal 1 (backend):

    cd backend && pip install -r requirements.txt && python app.py

Terminal 2 (frontend):

    cd frontend && npm install && npm run dev
Open http://localhost:5173. Needs Node 20.19+ or 22.12+.

## Phases
1. React UI and slot selection (done)
2. Flask REST API (done)
3. MySQL (done)
4. (done: see Demo data)
    Capacity and grouping
5. Route optimisation (done: `python evaluate.py`)  6. Tests, demo data, deployment (done: see docs/deployment.md and docs/demo-script.md)
