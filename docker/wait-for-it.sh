#!/usr/bin/env bash
# wait-for-it.sh from https://github.com/vishnubob/wait-for-it
set -e

HOST=$1
shift
PORT=$1
shift

timeout=30
strict=false

while [[ "$1" != "" ]]; do
  case "$1" in
    --timeout=*)
      timeout="${1#*=}"
      ;;
    --strict)
      strict=true
      ;;
  esac
  shift
done

echo "Waiting for $HOST:$PORT to be available..."

for i in $(seq $timeout); do
  if nc -z "$HOST" "$PORT"; then
    echo "$HOST:$PORT is available"
    exit 0
  fi
  sleep 1
done

if [ "$strict" = true ]; then
  echo "Timeout waiting for $HOST:$PORT"
  exit 1
fi
