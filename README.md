# Mira

A Django application for algebra courses, assignments, quizzes, and student progress.

## Quick start

Run these commands from the repository root with Docker Desktop running:

1. Copy `.env.example` to `.env`:

   ```powershell
   Copy-Item .env.example .env
   ```

2. Set `DJANGO_SECRET_KEY` and `POSTGRES_PASSWORD` in `.env`. See the [development guide](documentation/development.md) for key generation and environment details.
3. Build and start the application:

   ```powershell
   docker compose up -d --build
   ```

Open [Mira](http://localhost:8000). Startup applies migrations and runs the existing demo seed command.

## Development guides

- [Development setup, administration, testing, and shutdown](documentation/development.md)
- [Current demonstration accounts and sample data](documentation/seeding.md)

## Repository layout

- `accounts/`, `courses/`, `assessments/`, `question_bank/`, `quizzes/`, and `public/`: Django apps, including their templates, tests, and migrations.
- `config/`: Django settings and project routing.
- `templates/`: shared page layouts.
- `infrastructure/`: Django app for seeding, with Docker image and startup files in `docker/`.
- `documentation/`: development and demonstration-data guides.
- `.github/workflows/`: continuous integration.

Compose, environment examples, dependencies, and `manage.py` stay at the repository root. Uploaded media and database files are runtime data and are not source code.

Attribution:
Knowledge base icon created by HideMaru —
[Flaticon](https://www.flaticon.com/free-icons/knowledge-base).