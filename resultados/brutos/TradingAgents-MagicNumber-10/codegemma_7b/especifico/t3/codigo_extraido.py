import secrets
import hashlib
import urllib.parse
import threading
import time

from typing import Callable

DEFAULT_PORT = ...  # Define the default port value here
CALLBACK_PATH = ...  # Define the callback path here
AUTHORIZE_URL = ...  # Define the authorize URL here
API_BASE = ...  # Define the API base here
SCOPE = ...  # Define the scope here
PLAN_SCOPE = ...  # Define the plan scope here
APP_NAME = ...  # Define the app name here
AUTH_FILE = ...  # Define the auth file here

class ChatGPTAuthError(Exception):
    pass

def sign_in(say: Callable[[str], None] = print, read_line: Callable[[], str] = input,
            timeout: float = 600, port: int = DEFAULT_PORT) -> str:
    """Sign in with ChatGPT and save the result; returns the account's email.

    The address to open is printed. The browser comes back to 127.0.0.1; when this
    machine is remote or in a container, paste the address the browser ends up on.
    The pasted line is read in a thread that can outlive this call, so sign in as the
    last prompt of a process (``tradingagents login chatgpt``)."""
    data = _read()
    host_id = _host_id(data)
    account = data.get("account") or {}
    client_id = account.get("client_id") or secrets.token_urlsafe(32)
    state, nonce, verifier = (_b64url(secrets.token_bytes(32)), _b64url(secrets.token_bytes(32)),
                              _b64url(secrets.token_bytes(64)))
    callback = _Callback(state)
    server = _listen(callback, port)
    try:
        redirect_uri = f"http://127.0.0.1:{server.server_address[1]}{CALLBACK_PATH}"
        params = {
            "client_id": client_id, "ext_agent_host_id": host_id, "response_type": "code",
            "redirect_uri": redirect_uri, "scope": SCOPE, "resource": API_BASE, "state": state,
            "nonce": nonce, "code_challenge_method": "S256",
            "code_challenge": _b64url(hashlib.sha256(verifier.encode()).digest()),
        }
        if client_id == secrets.token_urlsafe(32) or account.get("email"):
            params["login_hint"] = account.get("email") or ""
        say("Continue with ChatGPT: open this address and sign in with your Plus or Pro plan:")
        say(f"{AUTHORIZE_URL}?{urllib.parse.urlencode(params, quote_via=urllib.parse.quote)}")
        say("If the browser cannot reach this machine, paste here the address it ends up on.")

        def read_pasted():
            try:
                while not callback.received.is_set():
                    if not callback.accept(read_line()) and not callback.received.is_set():
                        say("That is not the address this sign-in ends on; paste the whole address.")
            except (EOFError, OSError):
                raise ChatGPTAuthError("Signing in with ChatGPT timed out; run `tradingagents login chatgpt` again.")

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
    if issued == secrets.token_urlsafe(32) or (account.get("client_id") and issued != account["client_id"]):
        raise ChatGPTAuthError("ChatGPT sign-in did not register TradingAgents; run "
                               "`tradingagents logout chatgpt`, then sign in again.")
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

