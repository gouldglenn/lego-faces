import io

import pytest
from google.cloud import datastore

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
    assert b'Lego Bouenz' in response.data


@pytest.mark.skip(reason='requires a running datastore')
def test_process_image_emulator(client):
    """
    check that the processed file is correctly
    stored in datastore. ! Requires the gcloud
    datastore emulator to be running
    """
    image_name = 'sample_image/test.jpg'
    data = {'file': (open(image_name, 'rb'), image_name)}
    response = client.post('/process_image', data=data)
    assert response.status_code == 302
    #  is the image stored in datastore ?
    datastore_client = datastore.Client()
    query = datastore_client.query(kind='processed_image')
    assert len(list(query.fetch())) > 0


def test_upload_wrong_file(client):
    """
    Check we reload the upload page if the file has not an authorized extension
    """
    image_name = 'foo.jpg'
    data = {'file': (io.BytesIO(b'some random data'), image_name)}
    response = client.post('/process_image', data=data)
    assert response.status_code == 400
    assert b'Invalid image' in response.data


@pytest.mark.skip(reason='requires a running datastore')
def test_process_image_get(client):
    """
    Check that the upload page is correctly loaded
    """
    r = client.get('/process_image')
    assert r.status_code == 200
    # Do we have a form to upload a file ?
    assert b'<form method="POST' in r.data
