## Local Setup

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

4. Apply the database migrations:

   ```powershell
   docker compose exec web python manage.py migrate
   ```

5. Optionally create an administrator:

   ```powershell
   docker compose exec web python manage.py createsuperuser
   ```

Open the application at [http://localhost:8000](http://localhost:8000)

### Use Django Admin

After creating a superuser, open [http://localhost:8000/admin/](http://localhost:8000/admin/) and sign in with its username and password.

Use the admin panel to create initial data in this order:

1. Users: assign each account the Teacher or Student role. Ordinary accounts do not need staff or superuser permissions.
2. Courses: select a teacher.
3. Enrollments: select a course and student.
4. Assignments: select a course and enter the assignment details.

The admin account and records persist between normal container restarts. Recreate them only after resetting the database.

If your database was migrated before the custom user model was added, it may require a reset or data migration. Do not delete a database containing data you need to preserve.

### Stop the application

```powershell
docker compose down
```

Database data is preserved between normal restarts. Running `docker compose down -v` will permanently delete the local database and media volumes.
