# Blood Link

> Project #69 - [Manzi's 100 GitHub Projects Roadmap](https://github.com/Manzi-ol)

A blood donation coordinator: hospital requests, donor registry, compatibility matching and a 90-day donor eligibility rule.

## Features

- Donor registry with blood type, district and last donation date
- Hospital requests with urgency and units needed
- Blood-type compatibility matching (including universal O-)
- 90-day eligibility window between donations
- Fulfil a request and log the donation

## Run

```bash
python -m venv .venv
.venv\Scripts\activate        # Windows
source .venv/bin/activate      # macOS / Linux
pip install -r requirements.txt
python app.py
```

Open http://127.0.0.1:5000. Data is stored in `app.db` (SQLite) next to the code.

## Routes

| Method | Path | Purpose |
|--------|------|---------|
| GET | `/` | Dashboard |
| GET | `/t/donors/` | List Donors |
| GET/POST | `/t/donors/new` | Create Donor |
| GET/POST | `/t/donors/<id>/edit` | Edit Donor |
| POST | `/t/donors/<id>/delete` | Delete Donor |
| GET | `/t/requests/` | List Requests |
| GET/POST | `/t/requests/new` | Create Request |
| GET/POST | `/t/requests/<id>/edit` | Edit Request |
| POST | `/t/requests/<id>/delete` | Delete Request |
| GET | `/t/donations/` | List Donations |
| GET/POST | `/t/donations/new` | Create Donation |
| GET/POST | `/t/donations/<id>/edit` | Edit Donation |
| POST | `/t/donations/<id>/delete` | Delete Donation |
| POST | `/requests/<id>/fulfill` | Match and fulfil |
| GET | `/donors/<id>` | Donor profile |

## Test

```bash
python -m unittest -v
```

## Layout

| File | Purpose |
|------|---------|
| `app.py` | App spec, custom routes and business rules |
| `kit.py` | Shared dashboard, CRUD screens, validation and UI |
| `test_app.py` | Tests |
| `requirements.txt` | Flask |

## How it works

`can_donate()` implements the compatibility table, and `eligible()` enforces the 90-day rule. `/requests/<id>/fulfill` picks the first eligible compatible donor, marks the request fulfilled and records the donation.

---

Built by [Manzi](https://github.com/Manzi-ol) - Phase 4: Full Stack & Impact.

## Deploy

[![Deploy to Render](https://render.com/images/deploy-to-render-button.svg)](https://render.com/deploy?repo=https://github.com/Manzi-ol/blood-donation-platform)

The repo ships a `render.yaml` blueprint, a `Procfile`, and a `Dockerfile`, so it can run on any container host:

```bash
docker build -t blood-donation-platform .
docker run -p 8000:8000 -e PORT=8000 blood-donation-platform
```
