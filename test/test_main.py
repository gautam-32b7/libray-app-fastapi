from fastapi.testclient import TestClient
from starlette import status

from main import app

client = TestClient(app)


# Test to ensure the endpoint returns a 200 and correct JSON response
def test_read_main():
    response = client.get('/healthy')
    assert response.status_code == status.HTTP_200_OK
    assert response.json() == {'status': 'healthy'}
