# Deployment

The Flask server also serves the built React app, so one web service is enough.

1. `cd frontend && npm install && npm run build` (creates `frontend/dist`).
2. Create a MySQL database on the host (PythonAnywhere and Railway both offer one) and note its host, user and password.
3. Set these environment variables on the host: `DB_HOST`, `DB_USER`, `DB_PASSWORD`, `DB_NAME`, `SECRET_KEY` (long random text), `ADMIN_KEY`, `DEPOT_LAT`, `DEPOT_LNG`.
4. `cd backend && pip install -r requirements.txt && python init_db.py`
5. Start with `gunicorn app:app` (see `Procfile`). Do not use `python app.py` in production: it runs debug mode.
6. Use HTTPS (the hosts above provide it); logins and the dispatcher key travel in requests.

I tested the gunicorn start and static serving locally, not on a specific host.

## Known limits (state them in your report)
- One depot; PIN-code locations are demo values for 10 PINs.
- Dispatcher access is a shared key, not user accounts.
- Delivery status and driver assignment are stored but have no screens yet.
- Distances are straight-line, not road distances.
