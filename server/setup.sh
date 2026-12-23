#!/usr/bin/env bash
# Installs the server on a Linux machine with Java 21. Safe to run again.
# Usage, from a clone of the repository: server/setup.sh [server.env]
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ENV_FILE="${1:-$HERE/server.env}"
[ -f "$ENV_FILE" ] || cp "$HERE/server.env.example" "$ENV_FILE"
# shellcheck disable=SC1090
source "$ENV_FILE"

for tool in java curl python3 tar; do
  command -v "$tool" >/dev/null || { echo "ERROR: install $tool first"; exit 1; }
done
java -version 2>&1 | grep -q 'version "21' || { echo "ERROR: Java 21 is needed"; exit 1; }

mkdir -p "$SERVER_DIR" "$BACKUP_DIR"
neo="$(grep '^neoforge' "$HERE/../pack.toml" | cut -d'"' -f2)"
if [ ! -f "$SERVER_DIR/libraries/net/neoforged/neoforge/$neo/unix_args.txt" ]; then
  installer="neoforge-$neo-installer.jar"
  curl -fL -o "$SERVER_DIR/$installer" "https://maven.neoforged.net/releases/net/neoforged/neoforge/$neo/$installer"
  (cd "$SERVER_DIR" && java -jar "$installer" --installServer)
fi
[ -f "$SERVER_DIR/packwiz-installer-bootstrap.jar" ] || curl -fL -o "$SERVER_DIR/packwiz-installer-bootstrap.jar" \
  https://github.com/packwiz/packwiz-installer-bootstrap/releases/latest/download/packwiz-installer-bootstrap.jar

if [ ! -f "$SERVER_DIR/server.properties" ]; then
  password="$(python3 -c 'import secrets; print(secrets.token_urlsafe(24))')"
  sed "s|^rcon.password=.*|rcon.password=$password|" "$HERE/server.properties.example" > "$SERVER_DIR/server.properties"
  chmod 600 "$SERVER_DIR/server.properties"
fi

# Accepting Mojang's EULA is your decision, so this script doesn't write it for you.
if ! grep -qs '^eula=true' "$SERVER_DIR/eula.txt"; then
  echo "Read https://aka.ms/MinecraftEULA and, if you agree, run:"
  echo "  echo eula=true > $SERVER_DIR/eula.txt"
fi
echo "Installed in $SERVER_DIR. Start it with: $HERE/start.sh $ENV_FILE"
