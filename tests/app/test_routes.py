import json

from app.run import app


def test_index():
    """
    check that the index of our app is correctly
    retrieved
    """
    response = app.test_client().get("/")
    assert response.status_code == 200
    assert b"welcome to legofaces" in response.data


def test_process_image():
    """
    check that our process image endpoint
    correctly returns the image sizes
    """
    img = open("sample_image/test.jpg", "rb")
    r = app.test_client().post("/api/process_image", data={"image": img})
    assert r.status_code == 200
    assert json.loads(r.data)["size"] == [1280, 960]
    img.close()
