#!/bin/sh
set -eu
cd /opt/xingke-v2
umask 077
stamp=$(date -u +%Y%m%dT%H%M%SZ)
cp -p tls-test/server.crt "tls-test/server.crt.before-$stamp"
openssl x509 -req -in tls-test/server.csr \
  -CA tls-test/ca.crt -CAkey tls-test/ca.key \
  -set_serial "0x$(openssl rand -hex 16)" \
  -out tls-test/server.next.crt -days 90 -sha256 \
  -extfile backend/ip-test-cert.cnf -extensions server_cert
openssl verify -CAfile tls-test/ca.crt -verify_ip 8.154.43.154 tls-test/server.next.crt
# Preserve the inode mounted into the running container.
dd if=tls-test/server.next.crt of=tls-test/server.crt status=none
docker exec xingke-v2-ip-test-proxy-1 nginx -t
docker exec xingke-v2-ip-test-proxy-1 nginx -s reload
openssl x509 -in tls-test/server.crt -noout -dates
