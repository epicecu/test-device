#!/bin/sh
# SPDX-License-Identifier: Apache-2.0
set -eu

serial=${1:-}
case "$serial" in
  ''|*[!0-9]*|0?*)
    echo "Supply the board serial number as an unsigned decimal integer." >&2
    exit 2
    ;;
esac
if [ "${#serial}" -gt 10 ] || [ "$serial" -gt 4294967295 ]; then
  echo "The board serial number must fit in an unsigned 32-bit integer." >&2
  exit 2
fi

root=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
uuid=$(printf '50524f47-5241-4d4d-8f52-1001%08x' "$serial")

# A fresh private directory avoids replacing an existing board's credentials.
umask 077
mkdir -p "$root/build"
output=$(mktemp -d "$root/build/ethernet-credentials.XXXXXXXX")
cd "$output"

openssl genpkey -algorithm EC -pkeyopt ec_paramgen_curve:P-256 -out ca.key.pem
openssl req -new -x509 -config /dev/null -key ca.key.pem -out ca.cert.pem \
  -subj '/CN=Programmor Test Device local CA' -days 365 -sha256 \
  -addext 'basicConstraints=critical,CA:TRUE,pathlen:0' \
  -addext 'keyUsage=critical,keyCertSign,cRLSign' \
  -addext 'subjectKeyIdentifier=hash'

openssl genpkey -algorithm EC -pkeyopt ec_paramgen_curve:P-256 -out device.key.pem
openssl req -new -config /dev/null -key device.key.pem -out device.csr.pem \
  -subj '/CN=Programmor Test Device'
cat > device.ext <<EOF
basicConstraints=critical,CA:FALSE
keyUsage=critical,digitalSignature
extendedKeyUsage=serverAuth
subjectKeyIdentifier=hash
authorityKeyIdentifier=keyid,issuer
subjectAltName=URI:urn:programmor:device:$uuid
EOF
openssl x509 -req -in device.csr.pem -CA ca.cert.pem -CAkey ca.key.pem \
  -CAcreateserial -days 30 -sha256 -extfile device.ext -out device.cert.pem
openssl verify -x509_strict -purpose sslserver -CAfile ca.cert.pem device.cert.pem

printf 'Device UUID: %s\nCredentials: %s\n' "$uuid" "$output"
printf 'Import only ca.cert.pem in Programmor Developer Mode. Keep both keys private.\n'
