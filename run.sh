cd "$(dirname "$0")" || exit 1

set -a
. ./.env || exit 1
set +a

: "${APP_PORT:?set it in .env}"

# python remove.py
python money/manage.py runserver "$APP_PORT"
