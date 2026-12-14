"""A small helper for the Polyscribe rewriting API. Needs: pip install requests"""
import os
import time

import requests

BASE = "https://api.polyscribe.io/v1"


class PolyscribeError(Exception):
    def __init__(self, status, type_, code, message):
        super().__init__(f"{status} {type_} ({code}): {message}")
        self.status, self.type, self.code, self.message = status, type_, code, message


def _headers():
    key = os.environ.get("POLYSCRIBE_KEY")
    if not key:
        raise SystemExit('Set your key first: export POLYSCRIBE_KEY="ps_live_YOUR_KEY"')
    return {"Authorization": f"Bearer {key}"}


def _check(res):
    if res.ok:
        return res.json()
    try:
        err = res.json().get("error", {})
    except ValueError:
        err = {}
    raise PolyscribeError(res.status_code, err.get("type", "error"), err.get("code", ""), err.get("message", res.text))


def get_rewrite(rewrite_id):
    return _check(requests.get(f"{BASE}/rewrites/{rewrite_id}", headers=_headers(), timeout=30))


def wait_for(rewrite_id, every=2, limit=600):
    """Poll a rewrite until it is ready or failed."""
    deadline = time.time() + limit
    while time.time() < deadline:
        job = get_rewrite(rewrite_id)
        if job["status"] == "ready":
            return job
        if job["status"] == "failed":
            raise PolyscribeError(502, "engine_error", "failed", str(job.get("error", "The rewrite failed.")))
        time.sleep(every)
    raise TimeoutError(f"Rewrite {rewrite_id} was still processing after {limit} seconds.")


def rewrite(text, style="casual"):
    """Rewrite text and wait for the result. Handles the 429 and 504 cases."""
    while True:
        res = requests.post(f"{BASE}/rewrite", headers=_headers(), json={"text": text, "style": style}, timeout=90)
        if res.status_code == 429:  # Over 60 requests a minute: wait as told, then retry.
            time.sleep(int(res.headers.get("Retry-After", "5")))
            continue
        if res.status_code == 504:  # Still running: collect it by id. Do not send it again.
            try:
                rewrite_id = res.json().get("id") or res.json().get("error", {}).get("id")
            except ValueError:
                rewrite_id = None
            if rewrite_id:
                return wait_for(rewrite_id)
        return _check(res)


def submit(text, style="casual"):
    """Submit a rewrite without waiting. Returns the job with its id."""
    return _check(requests.post(f"{BASE}/rewrites", headers=_headers(), json={"text": text, "style": style}, timeout=30))


def styles():
    return _check(requests.get(f"{BASE}/styles", headers=_headers(), timeout=30))["styles"]


def me():
    return _check(requests.get(f"{BASE}/me", headers=_headers(), timeout=30))
