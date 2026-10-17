# Create the local sample data before starting the service
import os
import subprocess
import sys

def manage(*arguments):
    subprocess.run(
        [sys.executable, "manage.py", *arguments],
        check=True,
    )

manage("migrate", "--noinput")

if os.getenv("SEED_ON_STARTUP", "false").strip().lower() == "true":
    manage("seed")

raise SystemExit(subprocess.call([
    sys.executable,
    "manage.py",
    "runserver",
    "0.0.0.0:8000",
]))
