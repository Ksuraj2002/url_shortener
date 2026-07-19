#!/bin/sh
set -eu

BASE_URL="${BASE_URL:-http://localhost:8000}"
RUN_ID=$(date +%s)
EMAIL="demo${RUN_ID}@example.com"
PASSWORD="DemoPass123!"

echo "Registering user"
curl -s -X POST "$BASE_URL/api/auth/register" \
  -H "Content-Type: application/json" \
  -d "{\"email\":\"$EMAIL\",\"password\":\"$PASSWORD\"}"

echo "Logging in"
login_response=$(curl -s -X POST "$BASE_URL/api/auth/login" \
  -H "Content-Type: application/json" \
  -d "{\"email\":\"$EMAIL\",\"password\":\"$PASSWORD\"}")
echo "$login_response"

ACCESS_TOKEN=$(python -c 'import json,sys; print(json.loads(sys.argv[1])["token"]["access_token"])' "$login_response")

echo "Creating short URL"
create_response=$(curl -s -X POST "$BASE_URL/api/urls" \
  -H "Authorization: Bearer $ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d "{\"original_url\":\"https://example.com/very/long/path\",\"custom_alias\":\"example-link-$RUN_ID\",\"expires_at\":\"2026-12-31T23:59:59Z\"}")
echo "$create_response"

SHORT_CODE=$(python -c 'import json,sys; print(json.loads(sys.argv[1])["short_code"])' "$create_response")

echo "Listing URLs"
curl -s "$BASE_URL/api/urls" -H "Authorization: Bearer $ACCESS_TOKEN"

echo "Updating alias"
updated_response=$(curl -s -X PATCH "$BASE_URL/api/urls/$SHORT_CODE" \
  -H "Authorization: Bearer $ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d "{\"custom_alias\":\"example-link-updated-$RUN_ID\"}")
echo "$updated_response"

UPDATED_SHORT_CODE=$(python -c 'import json,sys; print(json.loads(sys.argv[1])["short_code"])' "$updated_response")

echo "Reading analytics"
curl -s "$BASE_URL/api/urls/$UPDATED_SHORT_CODE/analytics" -H "Authorization: Bearer $ACCESS_TOKEN"

echo "Testing redirect"
curl -s -D - -o /dev/null "$BASE_URL/$UPDATED_SHORT_CODE"

echo "Deleting URL"
curl -i -X DELETE "$BASE_URL/api/urls/$UPDATED_SHORT_CODE" \
  -H "Authorization: Bearer $ACCESS_TOKEN"

echo "Logging out"
curl -s -X POST "$BASE_URL/api/auth/logout" \
  -H "Authorization: Bearer $ACCESS_TOKEN"

echo "Confirming revocation"
curl -i "$BASE_URL/api/urls" \
  -H "Authorization: Bearer $ACCESS_TOKEN"
