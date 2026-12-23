#!/bin/sh
set -eu
cd "$(dirname "$0")"
umask 077
domain=${1:-}
if ! printf '%s\n' "$domain" | grep -Eq '^[a-z0-9]([a-z0-9-]*[a-z0-9])?(\.[a-z0-9]([a-z0-9-]*[a-z0-9])?)+$'; then
    echo "Jalankan sh siapkan.sh demo.domain-kamu.id dengan nama domain huruf kecil, tanpa https://"
    exit 1
fi
if [ -e .env ] || [ -e kode_penilai.txt ]; then
    echo "Konfigurasi sudah ada. Gunakan docker compose up -d --build untuk menjalankan ulang."
    exit 1
fi
docker compose version
test -f data/review.csv
pengguna="$(id -u):$(id -g)"
if [ "$(id -u)" = 0 ]; then
    pengguna=10001:10001
fi
openssl rand -hex 24 > kode_penilai.txt
printf 'DOMAIN=%s\nPENGGUNA=%s\nANTREAN=review\n' "$domain" "$pengguna" > .env
chmod 700 data
chmod 600 kode_penilai.txt data/*.csv
if [ "$(id -u)" = 0 ]; then
    chown "$pengguna" kode_penilai.txt data data/*.csv
fi
docker compose config --quiet
docker compose up -d --build
echo "Periksa docker compose ps dan https://$domain/label"
echo "Baca kode akses dengan cat kode_penilai.txt lalu berikan secara pribadi."
