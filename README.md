# Engineering Labor Capitalization Tracker

A full-stack Django web app that replaces a manual Google Sheets capitalization workflow for tracking engineering labor. It provides secure, role-based access, structured data entry, and audit-ready reporting to support monthly capitalization and compliance needs.

## Highlights
- Role-based authentication (Admin/Manager) with least-privilege permissions
- CRUD for employees, teams, projects, hours, and PTO
- Automatic capitalization calculations
- CSV import/export for monthly reporting
- Historical data snapshots for audit readiness
- Dockerized development and deployment

## Tech Stack
- Django (Python)
- SQLite (default)
- Docker / Docker Compose

## Local Setup
1. Clone the repository.
2. Create and activate a virtual environment.
3. Install dependencies.
4. Run migrations and start the server.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r SProject/requirements.txt
python SProject/manage.py migrate
python SProject/manage.py runserver
```

## Docker Setup
```bash
docker-compose -f SProject/docker-compose.yml up --build
```

## Project Structure
- `SProject/` Django project root
- `SProject/mysite/` Core Django settings and URLs
- `SProject/polls/` App with domain models and business logic
- `SProject/static/` Static assets
- `SProject/scripts/` Utility scripts

## Notes
- Default database is SQLite at `SProject/db.sqlite3`.
- Update environment variables and secrets for production.

