# Deployment Notes (Phase 5 Prep)

This project is prepared for AWS deployment, but **no AWS resources are provisioned by this repo**. Configure credentials/resources in your AWS account.

## Environment

Copy `.env.example` to `.env` and set production values. Never commit secrets.

## Database (SQLite)

The project runs on SQLite. The database is a single file, `db.sqlite3`, in the project root; it is created by the migrations.

```env
DB_ENGINE=django.db.backends.sqlite3
DB_NAME=db.sqlite3
```

Run migrations:

```bash
python manage.py migrate
python manage.py seed_demo  # optional demo data
```

Operational notes:

- `db.sqlite3` is gitignored. It holds **all** records, so back it up before redeploying and never copy it over a live one.
- SQLite allows a single writer at a time. That is fine for the assessment workload and for a single Gunicorn worker; it is not suitable for concurrent writes at scale.
- If the instance is replaced, the database goes with it. Mount `/var/lib` on persistent storage, or move to a server database before any real use.

### Switching to PostgreSQL (optional)

`config/settings.py` already reads the database configuration from the environment. To move to PostgreSQL (for example AWS RDS), install the driver and change `DB_ENGINE`:

```bash
pip install psycopg2-binary
```

```env
DB_ENGINE=django.db.backends.postgresql
DB_NAME=industrial_portal
DB_USER=...
DB_PASSWORD=...
DB_HOST=your-rds-endpoint.rds.amazonaws.com
DB_PORT=5432
DB_SSLMODE=require
```

## AWS S3 (Media/Documents)

Set:

```env
USE_S3=True
AWS_ACCESS_KEY_ID=...
AWS_SECRET_ACCESS_KEY=...
AWS_STORAGE_BUCKET_NAME=...
AWS_S3_REGION_NAME=ap-south-1
```

When `USE_S3=True`, Django uses `storages.backends.s3boto3.S3Boto3Storage` for media. Static files use WhiteNoise.

## Resend

Set:

```env
RESEND_API_KEY=...
DEFAULT_FROM_EMAIL=Industrial Portal <noreply@yourdomain>
```

If unset, emails use console backend.

## EC2 / Gunicorn / Nginx

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env  # edit
python manage.py migrate
python manage.py collectstatic --noinput
gunicorn config.wsgi:application -c deploy/gunicorn.conf.py
```

Use `deploy/nginx.conf.example` as a starting point. Put Nginx in front of Gunicorn, enable HTTPS, and set secure env vars:

```env
DJANGO_DEBUG=False
DJANGO_ALLOWED_HOSTS=yourdomain
CSRF_TRUSTED_ORIGINS=https://yourdomain
USE_SECURE_PROXY=True
SECURE_SSL_REDIRECT=True
SESSION_COOKIE_SECURE=True
CSRF_COOKIE_SECURE=True
```

## Security checklist

- No hardcoded secrets.
- `DEBUG=False` in production.
- HTTPS via ALB/Nginx/Certbot.
- Restrict S3 IAM permissions to the one bucket.
- Back up `db.sqlite3` (and the S3 bucket) on a schedule.
- Run `python manage.py check --deploy` in production env.
