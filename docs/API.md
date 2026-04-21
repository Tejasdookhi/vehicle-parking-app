# API Endpoints (JSON)

The app is primarily server-rendered (Jinja2). A few JSON endpoints are included for dashboards.

## Admin

- `GET /admin/stats.json`
  - Returns total lots, total spots, occupied spots, available spots

## User

- `GET /user/stats.json`
  - Returns active booking indicator, total bookings, completed bookings

