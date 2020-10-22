import io

import pytest

from app.run import app


@pytest.fixture
def client():
    return app.test_client()


def test_index(client):
    """
    check that the index of our app is correctly
    retrieved
    """
    response = client.get('/')
    assert response.status_code == 200
    assert b'welcome to legofaces' in response.data


def test_process_image_post(client):
    """
    check that our process image endpoint
    correctly returns the transformed image
    """
    image_name = 'sample_image/test.jpg'
    data = {'file': (open(image_name, 'rb'), image_name)}
    response = client.post('/api/process_image', data=data)
    assert response.status_code == 302


def test_upload_wrong_file(client):
    """
    Check we reload the upload page if the file has not an authorized extension
    """
    image_name = 'foo.jpg'
    data = {'file': (io.BytesIO(b'some random data'), image_name)}
    response = client.post('/api/process_image', data=data)
    assert response.status_code == 400
    assert b'Invalid image' in response.data


def test_process_image_get(client):
    """
    Check that the upload page is correctly loaded
    """
    r = client.get('/api/process_image')
    assert r.status_code == 200
    # Do we have a form to upload a file ?
    assert b'<form method="POST' in r.data
