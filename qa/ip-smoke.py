"""Public-IP smoke test. Trust only the test CA; never print credentials/tokens."""
import json
import secrets
import ssl
from pathlib import Path
from urllib.request import Request, build_opener, HTTPSHandler, ProxyHandler
from urllib.error import HTTPError

base = "https://8.154.43.154/api/v1"
context = ssl.create_default_context(cafile=str(Path(__file__).resolve().parents[1] / "dist/xingke-ip-test-ca.crt"))
assert context.check_hostname and context.verify_mode == ssl.CERT_REQUIRED
client = build_opener(ProxyHandler({}), HTTPSHandler(context=context))


def request(method, path, body=None, token=None):
    headers = {"Accept": "application/json"}
    if token:
        headers["Authorization"] = "Bearer " + token
    if body is not None:
        headers["Content-Type"] = "application/json"
    req = Request(base + path, data=json.dumps(body).encode() if body is not None else None, headers=headers, method=method)
    try:
        response = client.open(req, timeout=15)
    except HTTPError as error:
        response = error
    with response:
        return response.status, json.loads(response.read())


def check(label, result, expected):
    status, body = result
    print(f"{label}: HTTP {status}", flush=True)
    assert status == expected, f"{label}: expected {expected}, received {status}"
    return body


def main():
    health = check("health", request("GET", "/health"), 200)
    assert health["ok"] is True
    check("unauthenticated read denied", request("GET", "/me/data"), 401)
    username = "iptest_" + secrets.token_hex(6)
    password = secrets.token_urlsafe(24)
    tokens = []
    try:
        registered = check("register", request("POST", "/auth/register", {"username": username, "password": password, "nickname": "IP smoke test"}), 201)
        tokens.append(registered["accessToken"])
        logged_in = check("login", request("POST", "/auth/login", {"username": username, "password": password}), 200)
        tokens.append(logged_in["accessToken"])
        data = check("authenticated data read", request("GET", "/me/data", token=tokens[-1]), 200)
        assert data["user"]["userId"] == registered["user"]["userId"]
        assert data["document"] is None and data["revision"] == 0
        check("logout", request("POST", "/auth/logout", token=tokens[-1]), 200)
        check("revoked session denied", request("GET", "/me/data", token=tokens[-1]), 401)
        tokens.pop()
        print("PASS: public IP HTTPS, certificate chain/IP validation, registration, login and authorization", flush=True)
        print("Empty test account retained: " + username, flush=True)
    finally:
        for token in tokens:
            check("test session cleanup", request("POST", "/auth/logout", token=token), 200)


if __name__ == "__main__":
    main()
