#!/bin/sh
set -eu
cd /opt/xingke-v2
umask 077
mkdir -p tls-test
if [ ! -f tls-test/ca.key ]; then
    openssl req -x509 -newkey rsa:3072 -nodes -days 365 \
        -keyout tls-test/ca.key -out tls-test/ca.crt \
        -subj '/CN=Xingke private API test CA' \
        -addext 'basicConstraints=critical,CA:TRUE' \
        -addext 'keyUsage=critical,keyCertSign,cRLSign'
fi
if [ ! -f tls-test/server.crt ]; then
    openssl req -new -newkey rsa:2048 -nodes \
        -keyout tls-test/server.key -out tls-test/server.csr \
        -subj '/CN=8.154.43.154'
    openssl x509 -req -in tls-test/server.csr \
        -CA tls-test/ca.crt -CAkey tls-test/ca.key -CAcreateserial \
        -out tls-test/server.crt -days 30 -sha256 \
        -extfile backend/ip-test-cert.cnf -extensions server_cert
fi
openssl verify -CAfile tls-test/ca.crt -verify_ip 8.154.43.154 tls-test/server.crt
docker compose -f compose.v2.yaml -f compose.v2.ip-test.yaml up -d ip-test-proxy
