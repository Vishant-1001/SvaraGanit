import pytest
from fastapi.testclient import TestClient

from svaraganit.api import app


@pytest.fixture(scope="session")
def client():
    with TestClient(app, raise_server_exceptions=False) as c:
        yield c
