import pytest
from fastapi.testclient import TestClient

from app.dependencies import get_storage
from app.main import app, room_manager


@pytest.fixture
def client() -> TestClient:
    get_storage().reset()
    room_manager.reset()
    with TestClient(app) as c:
        yield c
    get_storage().reset()
    room_manager.reset()
