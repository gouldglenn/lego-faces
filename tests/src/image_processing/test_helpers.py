import numpy as np
import pytest
from PIL import Image, UnidentifiedImageError

from src.image_processing.helpers import (
    load_image_as_array,
    load_pil_image,
    min_distance_id,
    min_distance_rgb,
)

image_path = 'sample_image/test.jpg'


def test_load_pil_image():
    """check that the image is correctly loaded"""
    im = load_pil_image(image_path)
    assert im is not None
    assert im.size == (1280, 960)


def test_error_loading_pil_image():
    """check that an error is thrown if the image cannot be loaded"""
    with pytest.raises(FileNotFoundError):
        load_pil_image('foo/bar')

    with pytest.raises(UnidentifiedImageError):
        load_pil_image('sample_image/fake.png')


def test_load_image_as_array():
    """Check that a given image is returned as an array"""
    im = load_image_as_array(image_path)
    assert type(im) == np.ndarray
    assert len(im) == 9


def test_error_image_too_small(mocker):
    """ check that we get an error if the image is too small"""
    mocker.patch(
        'src.image_processing.helpers.load_pil_image',
        return_value=Image.Image()
    )

    with pytest.raises(IndexError):
        load_image_as_array(load_image_as_array('.'))


def test_min_distance_rgb():
    """check that computation of min distance rgb is ok"""
    a = np.array([[1, 2, 3], [4, 5, 6]])
    colors = np.array([[1, 2, 3], [4, 5, 6]])
    min_d = min_distance_rgb(a, colors)
    assert type(min_d) == np.ndarray
    assert np.sum(min_d) == 6
    assert len(min_d) == 3


def test_min_distance_id():
    """check that computation of min distance id is ok"""
    a = np.array([[1, 2, 3], [4, 5, 6]])
    colors = np.array([[1, 2, 3], [4, 5, 6]])
    min_id = min_distance_id(a, colors)
    assert type(min_id) == np.int64
    assert min_id == 0
