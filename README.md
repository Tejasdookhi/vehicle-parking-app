# Vehicle Parking App (Flask + SQLite)

Full-stack parking management system for 4-wheeler parking with **Admin** and **User** roles.

## Quick start (Windows / PowerShell)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python app.py
```

Open: `http://127.0.0.1:5000`

## Default Admin Credentials

Admin is auto-created when the database initializes.

- Username: `admin`
- Password: `admin123`

Change via env vars:

- `VEHICLE_PARKING_ADMIN_USERNAME`
- `VEHICLE_PARKING_ADMIN_PASSWORD`

## Database

SQLite DB is created automatically via SQLAlchemy models on first run:

- `instance/vehicle_parking.db`

