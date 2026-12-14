#!/usr/bin/env bash
# Polyscribe API: every endpoint as a cURL command.
# Usage: export POLYSCRIBE_KEY="ps_live_YOUR_KEY", then run the command you need.
set -euo pipefail
BASE="https://api.polyscribe.io/v1"
AUTH="Authorization: Bearer ${POLYSCRIBE_KEY:?Set POLYSCRIBE_KEY first}"

case "${1:-rewrite}" in
  rewrite)   # Rewrite and wait for the result.
    curl -sS "$BASE/rewrite" -H "$AUTH" -H "Content-Type: application/json" \
      -d '{"text": "Artificial intelligence has fundamentally transformed modern business operations.", "style": "casual"}' ;;
  submit)    # Submit a long job; answers 202 with an id.
    curl -sS "$BASE/rewrites" -H "$AUTH" -H "Content-Type: application/json" \
      -d '{"text": "Artificial intelligence has fundamentally transformed modern business operations.", "style": "witty"}' ;;
  status)    # Check a submitted job: ./examples.sh status rw_8241
    curl -sS "$BASE/rewrites/${2:?Pass the rewrite id}" -H "$AUTH" ;;
  styles)    # List the writing styles your key can use.
    curl -sS "$BASE/styles" -H "$AUTH" ;;
  me)        # Your plan and remaining credits.
    curl -sS "$BASE/me" -H "$AUTH" ;;
  *) echo "Usage: $0 {rewrite|submit|status <id>|styles|me}" >&2; exit 1 ;;
esac
echo
