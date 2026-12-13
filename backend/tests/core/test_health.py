from fastapi.testclient import TestClient
from app.main import create_app


def test_health_correlates_request(tmp_path):
    with TestClient(create_app(tmp_path / 'test.db')) as client:
        response = client.get('/api/v1/health')
        assert response.status_code == 200
        assert response.json()['request_id'] == response.headers['X-Request-ID']
        assert response.json()['data']['provider_mode'] == 'fixture'
