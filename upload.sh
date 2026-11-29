if [ $# -lt 1 ] || [ $# -gt 2 ]; then
    echo "Usage: $0 <file.xlsx> [ofx_dir]" >&2
    exit 1
fi

[ -f "$1" ] || { echo "File not found: $1" >&2; exit 1; }
[ -z "$2" ] || [ -d "$2" ] || { echo "Directory not found: $2" >&2; exit 1; }

# Resolve before changing directory, so relative paths keep working
file="$(realpath "$1")"
ofx_dir=""
[ -z "$2" ] || ofx_dir="$(realpath "$2")"
cd "$(dirname "$0")" || exit 1

clear
python stock_upload.py --file "$file" ${ofx_dir:+--ofx-dir "$ofx_dir"}
