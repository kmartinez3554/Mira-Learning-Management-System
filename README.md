## Local Setup

### Prerequisites

Install [Docker Desktop](https://www.docker.com/products/docker-desktop/).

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

3. Build and start the containers:

   ```powershell
   docker compose up -d --build
   ```

4. Apply the database migrations:

   ```powershell
   docker compose exec web python manage.py migrate
   ```

5. Optionally create an administrator:

   ```powershell
   docker compose exec web python manage.py createsuperuser
   ```

Open the application at [http://localhost:8000](http://localhost:8000)

### Stop the application

```powershell
docker compose down
```

Database data is preserved between normal restarts. Running `docker compose down -v` will permanently delete the local database volume.