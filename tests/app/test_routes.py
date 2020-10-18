import io
import json

from app.run import app


def test_index():
    """
    check that the index of our app is correctly
    retrieved
    """
    response = app.test_client().get('/')
    assert response.status_code == 200
    assert b'welcome to legofaces' in response.data


def test_process_image_get():
    """
    Check that we correctly the upload page
    """
    r = app.test_client().get('/api/process_image')
    assert r.status_code == 200


def test_process_image_post():
    """
    check that our process image endpoint
    correctly returns the image sizes
    """
    image_name = 'sample_image/test.jpg'
    data = {'file': (open(image_name, 'rb'), image_name)}
    response = app.test_client().post('/api/process_image', data=data)
    assert response.status_code == 200
    assert 'image received.' in json.loads(response.data)['message']


def test_upload_wrong_file():
    """
    Check we reload the upload page if the file has not an authorized extension
    """
    image_name = 'foo.jpg'
    data = {'file': (io.BytesIO(b'some random data'), image_name)}
    response = app.test_client().post('/api/process_image', data=data)
    assert response.status_code == 200
    assert b'wrong file' in response.data


def test_get_upload_image():
    """
    Check that the upload page is correctly loaded
    """
    r = app.test_client().get('/api/process_image')
    assert r.status_code == 200
    # Do we have a form to upload a file ?
    assert b'<form method="POST' in r.data
