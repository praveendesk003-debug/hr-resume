from fastapi.testclient import TestClient
from hrresume.main import app

client=TestClient(app)


def test_demo_and_compile_flow():
    demo=client.get('/api/v1/demo')
    assert demo.status_code == 200
    data=demo.json()
    response=client.post(f"/api/v1/profiles/{data['profile']['id']}/compile",json=data['role'])
    assert response.status_code == 200
    assert response.json()['requirements']


def test_unknown_profile_is_404():
    response=client.post('/api/v1/profiles/missing/compile',json={'title':'HRBP','requirements':[{'label':'Onboarding'}]})
    assert response.status_code == 404
