if [ $# -gt 1 ]; then
    echo "Usage: $0 [accounts.json]" >&2
    exit 1
fi

# Optional file with the initial accounts; resolved before changing directory
accounts=""
if [ -n "$1" ]; then
    [ -f "$1" ] || { echo "File not found: $1" >&2; exit 1; }
    accounts="$(realpath "$1")"
fi

cd "$(dirname "$0")" || exit 1

set -a
. ./.env || exit 1
set +a

# Validate everything before removing the database
: "${API_HOST:?set it in .env}" "${APP_PORT:?set it in .env}" "${WALLET_NAME:?set it in .env}"
: "${DJANGO_SUPERUSER_USERNAME:?set it in .env}" "${DJANGO_SUPERUSER_EMAIL:?set it in .env}"

API_URL="http://$API_HOST:$APP_PORT/api"

rm money/db.sqlite3
python money/manage.py migrate
python money/manage.py createsuperuser --username "$DJANGO_SUPERUSER_USERNAME" --email "$DJANGO_SUPERUSER_EMAIL"

curl -X POST "$API_URL/wallets/" -H 'Content-Type: application/json' -d "{\"name\": \"$WALLET_NAME\"}"

if [ -n "$accounts" ]; then
    curl -X POST "$API_URL/accounts/" -H 'Content-Type: application/json' --data-binary "@$accounts"
fi
