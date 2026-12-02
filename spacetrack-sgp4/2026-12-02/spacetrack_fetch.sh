#!/usr/bin/env bash
# Fetch the last 14 days of TLEs for six satellites from Space-Track.org into one file.
#
# Run it in Terminal on your Mac:   bash spacetrack_fetch.sh
# It asks for your Space-Track username and password. The password is typed hidden, is never
# written to disk, never appears in the command line or `ps`, and is not sent to anyone but
# www.space-track.org. Needs only bash and curl (both ship with macOS).
#
# Space-Track rules this script follows (https://www.space-track.org/documentation):
#   - fewer than 30 requests/minute and 300/hour: this makes 4 requests in total;
#   - GP_HISTORY is "1 / lifetime": download an object's history once and keep it. So the script
#     refuses to run again if its output file exists. Do not delete the file and rerun.
# The data is from USSPACECOM via Space-Track.org; cite that if you publish anything using it.
set -euo pipefail

BASE="${ST_BASE:-https://www.space-track.org}"
SATS="25544,20580,27424,33591,39084,41866"   # ISS, Hubble, Aqua, NOAA-19, Landsat 8, GOES-16 (GEO)
OUT="${1:-spacetrack-tles.tle}"

if [ -e "$OUT" ]; then
  echo "$OUT already exists. Space-Track asks that history is downloaded once and kept; not downloading again." >&2
  exit 1
fi

read -r -p "Space-Track username (your email): " ID
read -r -s -p "Space-Track password (typing is hidden): " PW
echo
[ -n "$ID" ] && [ -n "$PW" ] || { echo "username and password are both required" >&2; exit 1; }

JAR=$(mktemp "${TMPDIR:-/tmp}/spacetrack.XXXXXX")
BODY=$(mktemp "${TMPDIR:-/tmp}/spacetrack.XXXXXX")
trap 'rm -f "$JAR" "$BODY" "$OUT.part"; unset PW' EXIT

# Escape backslash and double quote for a curl config file, so odd passwords survive.
esc() { printf '%s' "$1" | sed -e 's/\\/\\\\/g' -e 's/"/\\"/g'; }

# Log in. The credentials go to curl on stdin as a config file, not on the command line.
code=$(printf 'data-urlencode = "identity=%s"\ndata-urlencode = "password=%s"\n' "$(esc "$ID")" "$(esc "$PW")" \
  | curl -sS --max-time 60 -K - -c "$JAR" -o "$BODY" -w '%{http_code}' "$BASE/ajaxauth/login")
unset PW
if [ "$code" != "200" ] || grep -qi 'fail' "$BODY"; then
  echo "Login failed (HTTP $code). Check the username and password, then run again." >&2
  exit 1
fi
echo "Logged in."

URL="$BASE/basicspacedata/query/class/gp_history/NORAD_CAT_ID/$SATS/CREATION_DATE/%3Enow-14/orderby/NORAD_CAT_ID%20asc,EPOCH%20asc/format/tle"
code=$(curl -sS --max-time 180 -b "$JAR" -o "$OUT.part" -w '%{http_code}' "$URL")
curl -sS --max-time 30 -b "$JAR" -o /dev/null "$BASE/ajaxauth/logout" || true   # always log out

if [ "$code" != "200" ] || [ ! -s "$OUT.part" ] || ! grep -q '^1 ' "$OUT.part"; then
  echo "Download failed or returned no TLEs (HTTP $code). First bytes of the reply:" >&2
  head -c 300 "$OUT.part" >&2 || true; echo >&2
  exit 1
fi
mv "$OUT.part" "$OUT"

echo "Saved $OUT: $(grep -c '^1 ' "$OUT") TLEs. Per satellite (NORAD id: count):"
grep '^1 ' "$OUT" | cut -c3-7 | sort | uniq -c | awk '{printf "  %d: %d\n", $2, $1}'
echo "Done. Please send me this file ($OUT). Do not rerun the script."
