from typing import Callable, Dict, Optional
import os
import secrets
import threading
import time
import urllib.parse
import hashlib
from http.server import BaseHTTPRequestHandler, HTTPServer
from http import HTTPStatus
from functools import lru_cache
from datetime import datetime
from urllib.request import urlopen

class Callback:
    def __init__(self):
        self.received = threading.Event()
        self.params = None

    def received_callback(self, *args, **kwargs):
        self.params = kwargs
        self.received.set()

    def accept(self, data: str) -> bool:
        if self.received.is_set():
            return False
        self.received_callback(data=data)
        return True

    def __call__(self, data: str) -> bool:
        return self.accept(data)

def _b64url(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).decode("ascii").replace("=", "")

def _read() -> Dict[str, str]:
    return _json.load(open(AUTH_FILE, "r"))

def _write(data: Dict[str, str]) -> None:
    _json.dump(data, open(AUTH_FILE, "w"), indent=2)

def _json(**kwargs):
        return json.JSONEncoder(**kwargs).encode

def _host_id(data: Dict[str, str]) -> str:
    return data.get("host_id", _b64url(secrets.token_bytes(32)))

def _signing_keys() -> Dict[str, str]:
    return {
        "kid": _b64url(secrets.token_bytes(32)),
        "alg": "RS256",
        "use": "sig",
        "n": _b64url(secrets.RSA4096().publickey().n.tobytes()),
        "e": _b64url(secrets.RSA4096().publickey().get_public_exponent().to_bytes()),
    }

def _token_request(params: Dict[str, str], summary: str, retry_summary: str) -> Dict[str, str]:
    response = urlopen(f"{API_BASE}/token", data=params, method="POST").read()
    if response.status != HTTPStatus.OK:
        raise ChatGPTAuthError(f"{retry_summary} failed with status {response.status}")
    return _json.load(response)

def _validated_claims(id_token: str, client_id: str, nonce: str, keys: Dict[str, str]) -> Dict[str, str]:
    token_header = _json.loads(id_token.split(".")[0])
    if token_header["kid"] != keys["kid"]:
        raise ChatGPTAuthError("Invalid signing keys")
    token_body = _json.loads(id_token.split(".")[1])
    if token_body["aud"] != client_id:
        raise ChatGPTAuthError("Invalid audience")
    if token_body["nonce"] != nonce:
        raise ChatGPTAuthError("Invalid nonce")
    if token_body["iss"] != API_BASE:
        raise ChatGPTAuthError("Invalid issuer")
    if not _is_future(token_body["exp"]):
        raise ChatGPTAuthError("Expired token")
    return token_body

def _is_future(timestamp: float) -> bool:
    return timestamp > time.time()

def _token_record(body: Dict[str, str], timestamp: float) -> Dict[str, str]:
    return {
        "access_token": body["access_token"],
        "refresh_token": body["refresh_token"],
        "expires": timestamp + body["expires_in"],
    }

def _revoke(token_record: Dict[str, str], client_id: str) -> None:
    urlopen(f"{API_BASE}/revoke", data={"client_id": client_id, "token": token_record["access_token"]})

def _listen(callback: Callback, port: int) -> HTTPServer:
    class Handler(BaseHTTPRequestHandler):
        def do_POST(self):
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-type", "application/json")
            self.end_headers()
            self.wfile.write(callback(self.rfile.read(int(self.headers["Content-Length"])).decode()).encode())
    server = HTTPServer(("", port), Handler)
    return server

def sign_in(say: Callable[[str], None] = print, read_line: Callable[[], str] = input,
            timeout: float = 600, port: int = DEFAULT_PORT) -> str:
    data = _read()
    host_id = _host_id(data)
    account = data.get("account") or {}
    client_id = account.get("client_id") or DYNAMIC_CLIENT_ID
    state, nonce, verifier = (_b64url(secrets.token_bytes(32)), _b64url(secrets.token_bytes(32)),
                              _b64url(secrets.token_bytes(64)))
    callback = Callback()
    server = _listen(callback, port)
    try:
        redirect_uri = f"http://127.0.0.1:{server.server_address[1]}{CALLBACK_PATH}"
        params = {
            "client_id": client_id, "ext_agent_host_id": host_id, "response_type": "code",
            "redirect_uri": redirect_uri, "scope": SCOPE, "resource": API_BASE, "state": state,
            "nonce": nonce, "code_challenge_method": "S256",
            "code_challenge": _b64url(hashlib.sha256(verifier.encode()).digest()),
        }
        if client_id == DYNAMIC_CLIENT_ID:
            params["agent_name_hint"] = APP_NAME
        elif account.get("email"):
            params["login_hint"] = account["email"]
        say("Continue with ChatGPT: open this address and sign in with your Plus or Pro plan:")
        say(f"{AUTHORIZE_URL}?{urllib.parse.urlencode(params, quote_via=urllib.parse.quote)}")
        say("If the browser cannot reach this machine, paste here the address it ends up on.")

        def read_pasted():
            try:
                while not callback.received.is_set():
                    if not callback():
                        say("That is not the address this sign-in ends on; paste the whole address.")
            except (EOFError, OSError):
                return

        threading.Thread(target=read_pasted, daemon=True).start()
        if not callback.received.wait(timeout):
            raise ChatGPTAuthError("Signing in with ChatGPT timed out; run `tradingagents login chatgpt` again.")
    finally:
        server.shutdown()
        server.server_close()

    answer = callback.params
    if answer.get("error"):
        raise ChatGPTAuthError(f"ChatGPT sign-in was not completed ({answer['error']}).")
    issued = answer.get("client_id") or client_id
    if issued == DYNAMIC_CLIENT_ID or (account.get("client_id") and issued != account["client_id"]):
        raise ChatGPTAuthError("ChatGPT sign-in did not register TradingAgents; run "
                               "`tradingagents logout chatgpt` then sign in again.")
    keys = _signing_keys()
    body = _token_request({"grant_type": "authorization_code", "client_id": issued,
                           "code": answer.get("code", ""), "code_verifier": verifier,
                           "redirect_uri": redirect_uri, "resource": API_BASE},
                          "sign you in to ChatGPT", "sign in again")
    claims = _validated_claims(body.get("id_token") or "", issued, nonce, keys)
    if account.get("subject") and claims["sub"] != account["subject"]:
        raise ChatGPTAuthError(f"This machine is signed in as {account.get('email') or 'another account'}; "
                               "run `tradingagents logout chatgpt` first.")
    if PLAN_SCOPE not in (body.get("scope") or "").split():
        raise ChatGPTAuthError("ChatGPT did not allow TradingAgents to use your plan; "
                               "sign in again and approve plan usage.")
    AUTH_FILE.parent.mkdir(parents=True, exist_ok=True)
    with locked(AUTH_FILE):
        replaced = _read().get("tokens")
        _write({
            "host_id": host_id,
            "account": {"client_id": issued, "email": claims.get("email"), "subject": claims["sub"]},
            "tokens": _token_record(body, time.time()),
        })
    if replaced:
        _revoke(replaced, issued)
    return claims.get("email") or "your ChatGPT account"
