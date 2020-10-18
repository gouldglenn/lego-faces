from app.utils import validate_image


def test_validate_image():
    """
    Check that our validation function detect good files
    """
    assert validate_image(open('sample_image/test.jpg', 'rb')) == '.jpg'


def test_validate_image_error():
    """
    Check that we get an error if the file is not an image
    """
    assert validate_image(open('sample_image/fake.png', 'rb')) != '.jpg'
