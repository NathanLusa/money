rm money/db.sqlite3
python money/manage.py migrate
python money/manage.py createsuperuser --username admin --email admin@example.com

curl -X POST http://127.0.0.1:8000/api/wallets/ -H 'Content-Type: application/json' -d '{"name": "Main"}'
curl -X POST http://127.0.0.1:8000/api/accounts/ -H 'Content-Type: application/json' -d '[]'