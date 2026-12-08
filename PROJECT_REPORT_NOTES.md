# Project Report Notes

## Purpose and architecture

`indus_portal` is a small Django project for tracking industrial profiles, approval/compliance work, and government support service requests. The `core` app contains the data models, forms, function-based views, routes, admin setup, tests, and templates. Django's built-in authentication, sessions, admin, and SQLite database are used.

## Database schema

The app defines exactly three models:

- `IndustryProfile`: belongs to a built-in `User` through `owner`; stores company name, sector, district, and creation time.
- `ApprovalAndCompliance`: belongs to an industry profile; stores request type, title, due date, status, and remarks. Statuses are Pending, Approved, and Action required.
- `SupportServiceRequest`: belongs to an industry profile; stores scheme name, application date, status, and notes. Statuses are Applied, Under review, and Sanctioned.

The foreign keys use cascade deletion so records belonging to a deleted user or industry are removed. SQLite is configured in `indus_portal/settings.py`.

## Main URL routes

| Route | Purpose |
| --- | --- |
| `/` | Public portal overview and quick record counts |
| `/register/` | Create an account and sign in |
| `/login/` | Sign in with a username and password |
| `/logout/` | Sign out using a CSRF-protected POST form |
| `/dashboard/` | Show the logged-in user's profiles and requests |
| `/industry/add/` | Register an industry profile |
| `/approval/add/` | Submit an approval or compliance item |
| `/support/add/` | Submit a support service request |
| `/approval/<int:pk>/` | Show one owned approval/compliance record |
| `/officer-login/` | Sign in with a staff account for the custom officer portal |
| `/officer-dashboard/` | Review registered companies and summary counts; filter by status or district |
| `/officer-dashboard/company/<int:pk>/` | Review a company profile and update its approval, compliance, and support records |
| `/admin/` | Django admin for officer review and status updates |

## How the modules work

- `models.py` defines the three database tables and their status/type choices.
- `forms.py` defines account registration and model forms. Approval and support forms limit industry choices to profiles owned by the current user.
- `views.py` uses function-based views for the overview, authentication, dashboard, form submissions, and a protected detail page. Successful submissions redirect to the dashboard (POST-Redirect-GET).
- The custom officer portal uses Django's built-in staff flag. Staff can review companies and all related records, filter the company list, and update request statuses and remarks or notes.
- `core/urls.py` maps named routes to views; `indus_portal/urls.py` includes them and exposes Django admin.
- `admin.py` registers all three models with useful list columns and filters, allowing staff to review and update statuses.
- `core/templates/core/` contains a shared navigation layout plus pages for the overview, account forms, dashboard, reusable data-entry form, and item detail.
- The dashboard saves `last_visited_section` in the session and sets a `portal_last_section` cookie.
- `tests.py` checks the home page, related model creation, authentication behavior, and that only staff can access the officer dashboard.

## Setup and verification

From the project folder run:

```powershell
python manage.py makemigrations
python manage.py migrate
python manage.py test
```

For local development, create an admin account with `python manage.py createsuperuser`, then start the server with `python manage.py runserver`.
