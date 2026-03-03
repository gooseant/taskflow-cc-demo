import pytest
from fastapi.testclient import TestClient

from app.main import app, store


@pytest.fixture(autouse=True)
def clear_store():
    """Reset the in-memory store between tests."""
    store.clear()
    yield
    store.clear()


@pytest.fixture
def client():
    return TestClient(app)
