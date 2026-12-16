# LookFashion — release checklist

## Local development
Use Python 3.12, create a virtual environment, install requirements.txt and copy .env.example to .env. Set a unique SECRET_KEY. Run:
```sh
python manage.py migrate
python manage.py collectstatic --noinput
python manage.py test
python manage.py runserver
```

## Render staging
Connect the repository as a Blueprint using render.yaml and feature/lookfashion-redesign. Review paid service and database plans before provisioning. Configure CLOUDINARY_URL and WHATSAPP_NUMBER privately. Do not reuse exposed credentials. Verify /health/, static assets, product images, search, cart and mobile navigation. Create an administrator through a secure shell; never commit credentials.

## Data preservation
Back up the existing SQLite database and media before any migration or cleanup. Validate legacy image references and migration history against a copy. Import data into staging PostgreSQL and reconcile counts and monetary totals. Do not delete the original database until recovery is verified.

## Release gates
- All CI jobs pass on the release commit.
- Rotate previously committed secrets; assess Git history exposure.
- Verify production configuration with manage.py check --deploy.
- Validate desktop/mobile layouts and accessibility in a browser.
- Verify staging health, persistent media and database backups.
- Review pull request before merging to main.
- Configure production service to deploy main only after approval.

## Rollback
Keep the previous deploy and database backup. A code rollback alone may not reverse database migrations. Review schema compatibility before restoring.
