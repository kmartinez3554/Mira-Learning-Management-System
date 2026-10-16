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

Use the admin panel to create initial data in this order:

1. Users: assign each account the Teacher or Student role. Ordinary accounts do not need staff or superuser permissions.
2. Courses: select a teacher.
3. Enrollments: select a course and student.
4. Assignments: select a course and enter the assignment details.

The admin account and records persist between normal container restarts. Recreate them only after resetting the database.

If your database was migrated before the custom user model was added, it may require a reset or data migration. Do not delete a database containing data you need to preserve.

### Demonstration data

See [Current demonstration data](seeding.md) for accounts, enrollments, and assignments created at startup.

### Run tests

With the containers running:

```powershell
docker compose exec -T web python manage.py test --verbosity 2 --noinput
```

Django creates a separate test database and removes it when the suite finishes. The GitHub Actions workflow runs the same suite using Docker Compose.

### Infrastructure layout

`compose.yaml` builds from the repository root using `infrastructure/docker/Dockerfile`. The image keeps `/app` as its working directory and launches `infrastructure/docker/start.py`. Startup applies migrations, runs the existing `seed` command, and starts the development server in that order. A migration or seed failure stops startup.

The root build context preserves the Dockerfile's copy paths. Compose keeps the source bind mount, PostgreSQL and media volumes, service names, and ports in its root configuration.

Feature templates belong in each app's `templates/<app_name>/` directory. Shared layouts remain in the root `templates/` directory.

### Stop the application

```powershell
docker compose down
```

Database data is preserved between normal restarts. Running `docker compose down -v` will permanently delete the local database and media volumes.

