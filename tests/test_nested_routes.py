import asyncio

from unittest.mock import AsyncMock, patch
from fastapi.testclient import TestClient

from target_app.main import app
from target_app.nested_routes import (
    non_blocking_worker,
    blocking_worker
)

client = TestClient(app)


def test_nested_io():
    response = client.get("/nested-io")

    assert response.status_code == 200

    assert response.json() == {
        "message": "Non-blocking work completed"
    }

def test_nested_block():
    response = client.get("/nested-block")

    assert response.status_code == 200

    assert response.json() == {
        "message": "Blocking work completed"
    }

def test_non_blocking_worker():

    with patch(
        "target_app.nested_routes.asyncio.sleep",
        new_callable=AsyncMock
    ) as mock_sleep:

        result = asyncio.run(non_blocking_worker())

        mock_sleep.assert_awaited_once_with(0.2)

        assert result == "Non-blocking work completed"

def test_blocking_worker():

    with patch(
        "target_app.nested_routes.time.sleep"
    ) as mock_sleep:

        result = asyncio.run(blocking_worker())

        mock_sleep.assert_called_once_with(0.05)

        assert result == "Blocking work completed"