"""Tests for mock-data-api. Run: pip install pytest httpx && pytest.

Fully deterministic and offline: no LLM, no API key.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from fastapi.testclient import TestClient

from app import app

client = TestClient(app)


def test_root_and_health():
    body = client.get("/").json()
    assert body["service"] == "mock-data-api"
    assert "full_name" in body["types"]
    assert client.get("/health").json()["status"] == "ok"


def test_generate_records():
    r = client.post(
        "/generate",
        json={
            "schema": {
                "name": "full_name",
                "email": "email",
                "phone": "phone_id",
                "age": "int:18:60",
            },
            "count": 3,
        },
    )
    assert r.status_code == 200
    body = r.json()
    assert body["count"] == 3
    assert len(body["data"]) == 3
    for record in body["data"]:
        assert "@" in record["email"]
        assert record["phone"].startswith("+62")
        assert 18 <= record["age"] <= 60


def test_generate_unknown_type_is_400():
    r = client.post("/generate", json={"schema": {"x": "nope"}, "count": 1})
    assert r.status_code == 400
    assert "Unknown type" in r.json()["error"]


def test_generate_empty_schema_is_400():
    r = client.post("/generate", json={"schema": {}, "count": 1})
    assert r.status_code == 400
    assert "error" in r.json()
