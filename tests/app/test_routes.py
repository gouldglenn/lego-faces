import json

import cv2

from app.run import app


def test_index():
    """
    check that the index of our app is correctly
    retrieved
    """
    response = app.test_client().get('/')
    assert response.status_code == 200
    assert b'welcome to legofaces' in response.data


def test_process_image():
    """
    check that our process image endpoint
    correctly returns the image sizes
    """
    img = cv2.imread('sample_image/test.jpg')
    _, img_encoded = cv2.imencode('.jpg', img)
    r = app.test_client().post(
        '/api/process_image',
        headers={'content-type': 'image/jpeg'},
        data=img_encoded.tostring(),
    )
    assert r.status_code == 200
    assert json.loads(r.data)['message'] == 'image received. size=1280x960'
