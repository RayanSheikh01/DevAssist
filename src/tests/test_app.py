from fastapi.testclient import TestClient
from devassist.app import app

def test_status_returns_tool_names():
    with TestClient(app) as client:  # context manager triggers lifespan
        resp = client.get("/status")
    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "ok"
    assert {"ping", "read_file", "list_directory",
            "execute_shell", "web_search"}.issubset(set(body["tools"]))
