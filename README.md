# Keera Store

A full-stack e-commerce application with a React frontend and a Django REST API. It includes a product catalog, user registration and JWT login, shopping cart and order flows, and admin product, user, and order management.

## Technology

- Frontend: React, Redux, React Bootstrap
- Backend: Django, Django REST Framework, Simple JWT
- Database: SQLite

## Project layout

```text
backend/ecommerce/project/   Django project and API
frontend/                    React application
```

## Run locally

Use two terminals from the repository root.

### 1. Start the backend

```powershell
cd backend/ecommerce/project
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install Django djangorestframework djangorestframework-simplejwt django-cors-headers Pillow
$env:DJANGO_SECRET_KEY = (python -c "import secrets; print(secrets.token_urlsafe(50))")
python manage.py migrate
python manage.py runserver 127.0.0.1:8000
```

The API is available at `http://127.0.0.1:8000/api/`.

### 2. Start the frontend

```powershell
cd frontend
npm install
npm start
```

Open `http://localhost:3000`. The development server proxies `/api` requests to the backend at `http://127.0.0.1:8000`.

## Optional: load sample products

Create a Django superuser first, then run the product seeding script from the backend project directory:

```powershell
python manage.py createsuperuser
python seed_products.py
```

## Checks

Run the backend system check from `backend/ecommerce/project`:

```powershell
python manage.py check
```

Run frontend tests or build from `frontend`:

```powershell
npm test
npm run build
```

## Deploy the backend to Render

Create a Render Web Service connected to this repository with:

- Root directory: `backend/ecommerce/project`
- Build command: `pip install -r requirements.txt && python manage.py collectstatic --noinput && python manage.py migrate`
- Start command: `gunicorn project.wsgi:application`

Add a `DJANGO_SECRET_KEY` environment variable in Render with a newly generated secret (for example, generate one locally with `python -c "import secrets; print(secrets.token_urlsafe(50))"`). `DEBUG` defaults to `False`, and Render hostnames are allowed automatically. The local development settings use SQLite; configure a managed database before relying on persistent production data.
