# Create the local sample data before starting the service
import subprocess
import sys


for command in [('migrate', '--noinput'), ('seed',)]:
    subprocess.run([sys.executable, 'manage.py', *command], check=True)

raise SystemExit(subprocess.call([
    sys.executable, 'manage.py', 'runserver', '0.0.0.0:8000',
]))
