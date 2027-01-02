# Keera Store

A full-stack e-commerce application with a React frontend and a Django REST API. It includes a product catalog, user registration and JWT login, shopping cart and order flows, and admin product, user, and order management.

## Technology

- Frontend: React, Redux, React Bootstrap
- Backend: Django, Django REST Framework, Simple JWT
- Database: SQLite locally; PostgreSQL on Render

## Project layout

```text
E-Commerce/backend/ecommerce/project/   Django project and API
E-Commerce/frontend/                    React application
```

## Run locally

Use two terminals from the repository root.

### 1. Start the backend

```powershell
cd E-Commerce/backend/ecommerce/project
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install Django dj-database-url djangorestframework djangorestframework-simplejwt django-cors-headers Pillow "psycopg[binary]"
$env:DJANGO_SECRET_KEY = (python -c "import secrets; print(secrets.token_urlsafe(50))")
python manage.py migrate
python manage.py runserver 127.0.0.1:8000
```

The API is available at `http://127.0.0.1:8000/api/`.

### 2. Start the frontend

```powershell
cd E-Commerce/frontend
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

Run the backend system check from `E-Commerce/backend/ecommerce/project`:

```powershell
python manage.py check
```

Run frontend tests or build from `frontend`:

```powershell
npm test
npm run build
```

## Deploy the backend to Render

### Backend and database

1. Create a Render PostgreSQL database.
2. Create a Render **Web Service** connected to this repository. Set its **Root Directory** to `E-Commerce/backend/ecommerce/project`.
3. Configure the service:
   - Build command: `pip install -r requirements.txt && python manage.py collectstatic --noinput && python manage.py migrate`
   - Start command: `gunicorn project.wsgi:application`
4. Add these environment variables to the web service:
   - `DJANGO_SECRET_KEY`: a newly generated secret (for example, generate one locally with `python -c "import secrets; print(secrets.token_urlsafe(50))"`).
   - `DATABASE_URL`: the PostgreSQL database's **Internal Database URL** from the Render database's Connections page.

The app uses PostgreSQL when `DATABASE_URL` is set and falls back to SQLite for local development. Run `python manage.py createsuperuser` from the web service shell after deployment to create the production admin account; the local SQLite account is not transferred to PostgreSQL.

### Frontend

1. Create a Render **Static Site** connected to the same repository with **Root Directory** `E-Commerce/frontend`.
2. Set the build command to `npm install && npm run build` and the publish directory to `build`.
3. Add `REACT_APP_API_URL` with the deployed backend URL (for example, `https://your-backend.onrender.com`). This is baked into the frontend at build time.
