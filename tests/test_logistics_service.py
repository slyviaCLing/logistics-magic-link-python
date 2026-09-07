import json
from unittest.mock import patch

from src.logistics_service import InfraiClient, Shipment, request_magic_link


def test_exception_and_proof_decision():
    shipment = Shipment("LX-42")
    shipment.record_event("delivered", "2026-09-03T09:00:00Z")
    shipment.attach_proof("pod-LX-42.jpg")
    shipment.flag_exception("recipient unavailable")
    assert shipment.proof_files == ["pod-LX-42.jpg"]
    assert shipment.exception == "recipient unavailable"


def test_magic_link_uses_user_id_for_session():
    responses = [
        {"ok": True, "data": {"user_id": "u-1"}},
        {"ok": True, "data": {"session_id": "s-1"}},
    ]
    with patch.object(InfraiClient, "_request", side_effect=responses) as call:
        result = request_magic_link(InfraiClient(api_key="test"), "a@example.com", "A", "req-1")
    assert result == {"user_id": "u-1", "session_id": "s-1"}
    assert call.call_args_list[1].args == ("POST", "/v1/auth/session/create", {"user_id": "u-1", "method": "magic_link"})
