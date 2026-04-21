# Vehicle Parking App — Project Report

## 1) Objective
Build a multi-user parking management system for 4-wheeler parking with two roles: **Admin** and **User**. The system manages parking lots, parking spots, and reservations with automatic spot allocation.

## 2) Tech Stack
- Backend: Python Flask
- Frontend: HTML, Bootstrap, Jinja2
- Database: SQLite (auto-created from SQLAlchemy models)

## 3) Core Features
### Admin
- Login (admin user auto-created on DB init)
- CRUD parking lots (capacity auto-generates spots)
- View lot spot availability with color-coded badges
- View registered users
- Dashboard charts (Chart.js): occupied vs available spots, lots vs spots
- Delete lot only if all spots are empty and there is no reservation history for that lot

### User
- Register / login
- View parking lots and available spots
- Book a spot with auto-allocation (first available)
- Release spot (cost calculated by duration * price/hour)
- View parking history
- Dashboard summary + chart

## 4) Database Design
Tables: `users`, `parking_lots`, `parking_spots`, `reservations`  
See `docs/ER_DIAGRAM.md`.

## 5) Cost Calculation
- Price is stored as **per hour**
- On release: `cost = (duration_seconds / 3600) * price`, rounded to 2 decimals

## 6) Security / Auth
- Passwords are hashed (Werkzeug)
- Session auth via Flask-Login
- Role-based route protection (admin vs user)

## 7) How to Run
See `README.md`.

