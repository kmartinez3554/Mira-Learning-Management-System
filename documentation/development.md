# Development guide

Run the commands in this guide from the repository root.

### Prerequisites

Install and start [Docker Desktop](https://www.docker.com/products/docker-desktop/). Python is needed locally only for the secret-key command below.

### Start the application

1. Create your local environment file:

   ```powershell
   Copy-Item .env.example .env
   ```

2. Generate a Django secret key:

   ```powershell
   python -c "import secrets; print(secrets.token_urlsafe(50))"
   ```

   Replace the `DJANGO_SECRET_KEY` value in `.env` with the generated key.
   Set `POSTGRES_PASSWORD` to a local development password. Keep `POSTGRES_DB=mira`, `POSTGRES_USER=mira`, and `POSTGRES_HOST=database` to match Compose. Do not commit `.env`.

3. Build and start the containers:

   ```powershell
   docker compose up -d --build
   ```

   Startup automatically applies migrations and seeds local demonstration data.

4. Optionally create an administrator:

   ```powershell
   docker compose exec web python manage.py createsuperuser
   ```

Open the application at [http://localhost:8000](http://localhost:8000)

### Use Django Admin

After creating a superuser, open [http://localhost:8000/admin/](http://localhost:8000/admin/) and sign in with its email and password.


### Demonstration data

See [Current demonstration data](seeding.md) for accounts, enrollments, and assignments created at startup.

### Run tests

With the containers running:

```powershell
docker compose exec -T web python manage.py test --verbosity 2 --noinput
```

Django creates a separate test database and removes it when the suite finishes. The GitHub Actions workflow runs the same suite using Docker Compose.


### Stop the application

```powershell
docker compose down
```

Database data is preserved between normal restarts. Running `docker compose down -v` will permanently delete the local database and media volumes.

