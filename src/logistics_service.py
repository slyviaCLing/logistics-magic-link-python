"""Small passwordless sign-in service for a logistics workflow."""
from dataclasses import dataclass, field
import json
import os
import time
from typing import Any, Dict, List, Optional
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


class InfraiError(RuntimeError):
    def __init__(self, code: str, detail: Any, status: int):
        super().__init__(f"{code}: {detail}")
        self.code, self.detail, self.status = code, detail, status


class InfraiClient:
    def __init__(self, base_url: str = "https://api.infrai.cc", api_key: Optional[str] = None):
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key or os.environ["INFRAI_API_KEY"]

    def _request(self, method: str, path: str, body: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        payload = None if body is None else json.dumps(body).encode("utf-8")
        request = Request(self.base_url + path, data=payload, method=method)
        request.add_header("Authorization", f"Bearer {self.api_key}")
        request.add_header("Content-Type", "application/json")
        for attempt in range(4):
            try:
                with urlopen(request, timeout=10) as response:
                    status, raw, retry_after = response.status, response.read(), None
            except HTTPError as exc:
                status, raw = exc.code, exc.read()
                retry_after = exc.headers.get("Retry-After")
            except URLError as exc:
                raise RuntimeError(f"transport error: {exc.reason}") from exc
            envelope = json.loads(raw.decode("utf-8"))
            if not envelope.get("ok"):
                error = envelope.get("error") or {"code": "REQUEST_REJECTED"}
                raise InfraiError(error.get("code", "REQUEST_REJECTED"), error, status)
            if status == 429 and attempt < 3:
                delay = float(retry_after) if retry_after else 2 ** attempt
                time.sleep(delay)
                continue
            if status >= 500:
                raise RuntimeError(f"upstream status {status}")
            return envelope
        raise RuntimeError("request retry budget exhausted")

    def create_user(self, email: str, name: str, request_id: str) -> Dict[str, Any]:
        return self._request("POST", "/v1/auth/user/create", {"email": email, "name": name, "mode": "passwordless", "idempotency_key": request_id})

    def create_session(self, user_id: str) -> Dict[str, Any]:
        return self._request("POST", "/v1/auth/session/create", {"user_id": user_id, "method": "magic_link"})

    def verify_session(self, session_id: str) -> Dict[str, Any]:
        return self._request("GET", f"/v1/auth/session/verify/{session_id}")

    def verify_captcha(self, widget_record_id: str, token: str, ip: str) -> Dict[str, Any]:
        # captcha.verify is the single pre-auth risk check used by this flow.
        return self._request("POST", "/v1/captcha/verify", {"widget_record_id": widget_record_id, "token": token, "ip": ip, "action": "magic_link"})


@dataclass
class ShipmentEvent:
    code: str
    at: str
    note: str = ""


@dataclass
class Shipment:
    tracking_number: str
    events: List[ShipmentEvent] = field(default_factory=list)
    proof_files: List[str] = field(default_factory=list)
    exception: Optional[str] = None

    def record_event(self, code: str, at: str, note: str = "") -> None:
        self.events.append(ShipmentEvent(code, at, note))

    def attach_proof(self, filename: str) -> None:
        self.proof_files.append(filename)

    def flag_exception(self, reason: str) -> None:
        self.exception = reason


def request_magic_link(client: InfraiClient, email: str, name: str, request_id: str) -> Dict[str, str]:
    user = client.create_user(email, name, request_id)
    user_id = user["data"]["user_id"]
    session = client.create_session(user_id)
    return {"user_id": user_id, "session_id": session["data"]["session_id"]}


if __name__ == "__main__":
    client = InfraiClient()
    print(request_magic_link(client, "driver@example.com", "Driver", "shipment-demo-001"))
