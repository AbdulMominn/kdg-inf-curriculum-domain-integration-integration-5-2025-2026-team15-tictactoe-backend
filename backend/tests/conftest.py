import pytest
from fastapi.testclient import TestClient
from backend.api.app import app
from fastapi import FastAPI

@pytest.fixture
def client():
    return TestClient(app)

@pytest.fixture(autouse=True)
def mock_ai_service(monkeypatch):
    # Simple stub replacing httpx.Client.post used in Computer.choose_move
    import httpx

    def fake_post(self, url, json):
        board = json["board"]
        # choose first empty cell deterministically
        for r in range(3):
            for c in range(3):
                if board[r][c] == " ":
                    return httpx.Response(
                        status_code=200,
                        json={
                            "row": r,
                            "col": c,
                            "stats": None
                        }
                    )
        return httpx.Response(status_code=200, json={"row": 0, "col": 0, "stats": None})

    monkeypatch.setattr(httpx.Client, "post", fake_post)
    yield
