# Industrial Approvals & Government Support Portal

Academic prototype of an Indian industrial e-governance platform built with **Django server-rendered templates** (no React/TypeScript/SPA).

## Stack

- Python / Django 6
- Django Templates + HTML5 + CSS3 + Bootstrap 5
- Vanilla JavaScript (minimal)
- SQLite (PostgreSQL-ready via env; add `psycopg2-binary` to switch)
- django-axes (login lockout), django-anymail[Resend] (email)

## Implemented (Phases 1-4)

- **Auth & roles**: custom user, role-based access (Industrialist, Officer, Inspector, Admin), login/register/logout, password reset, email verification tokens, demo seed.
- **Dashboards**: role-specific dashboard shells and real counts where data exists.
- **Industrial Units**: owner-scoped CRUD.
- **Approvals**: catalogue, multi-step application (draft/details/docs/review-submit), tracking, document upload, application history.
- **Parallel departmental workflow**: `DepartmentalReview` per department, independent statuses, officer review actions with mandatory remarks for reject/changes, consolidated application status recompute.
- **Inspections**: inspector assignments, checklist/report submission, evidence photos.
- **Compliance**: rules/records, deadlines, overdue/expired sync, renewal action, admin rule management.
- **Schemes**: searchable/filterable public and logged-in listings, demo labeling, admin management.
- **Grievances**: ticket submission, attachments, status tracking, conversation history, admin response.
- **Notifications**: in-app notifications, mark read, email hooks (console by default; Resend via env).
- **Audit logs**: admin audit trail for key actions.
- **Analytics**: admin dashboard with Chart.js charts and KPI cards.
- **Admin**: user management, departments, approval catalogue CRUD, scheme/compliance/grievance management.

## Demo Accounts

Password for all: `Demo@12345`

| Role | Username |
|---|---|
| Industrialist | `industrialist` |
| Government Officer | `officer` |
| Inspector | `inspector` |
| Super Administrator | `admin` |

## Setup

Use Python 3.10 or newer. From the project root:

```bash
python -m venv .venv
```

Activate the environment:

```powershell
# Windows PowerShell
.\.venv\Scripts\Activate.ps1
```

```bash
# macOS / Linux
source .venv/bin/activate
```

Install dependencies and create your local environment file:

```bash
python -m pip install -r requirements.txt
```

Before the first run, copy `.env.example` to `.env` (`Copy-Item .env.example .env` in PowerShell, or `cp .env.example .env` on macOS/Linux). The defaults are for local development; set a unique `DJANGO_SECRET_KEY` and disable debug mode before deployment.

Then initialize the database and start the development server:

```bash
python manage.py migrate
python manage.py seed_demo
python manage.py runserver
```

Open `http://127.0.0.1:8000/`.

## Tests

```bash
python manage.py test
```

## Deployment Prep (Phase 5)

See `DEPLOYMENT.md` for RDS/S3/Resend/EC2 configuration notes. Includes `deploy/gunicorn.conf.py` and `deploy/nginx.conf.example`.

## Environment Variables

See `.env.example`. Key vars: `DJANGO_SECRET_KEY`, `DJANGO_DEBUG`, `DB_ENGINE/DB_*`, `RESEND_API_KEY`, `DEFAULT_FROM_EMAIL`, `USE_S3`, AWS credentials/bucket/region.

## Notes / Limitations

- Academic prototype; no real government submissions.
- 2FA packages are installed/configured but not fully wired into the custom login flow.
- S3/RDS/EC2 are config-ready but not provisioned; credentials must be supplied via env.
- Some admin workflows are simplified (basic CRUD) and can be expanded.
