rm money/db.sqlite3
python money/manage.py migrate
python money/manage.py createsuperuser --username admin --email admin@example.com

