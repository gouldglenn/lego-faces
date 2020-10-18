import cv2
import numpy as np
import pytest

from src.image_processing import LegoConverter

sample_image = 'sample_image/test.jpg'


@pytest.fixture
def legoconverter():
    return LegoConverter.LegoConverter(cv2.imread(sample_image))


def test_load_image(legoconverter):
    """check that we correctly load and transform an image to np array"""
    legoconverter.load_image(1, 'foo/bar')
    assert True  # Waiting for implementation


def test_reduce_resolution(legoconverter):
    """check that image resolution reduction is correctly working"""
    reshaped = legoconverter.reduce_resolution(2)
    assert np.sum(reshaped[0][0]) <= legoconverter.x_orig
    assert np.sum(reshaped[0][0]) <= legoconverter.y_orig


def test_return_to_original_resolution(legoconverter):
    """check that image resizing to original is working"""
    reduced = np.array([[[1, 46, 141], [136, 23, 232]]], dtype=np.uint8)
    ret = legoconverter.return_to_original_resolution(reduced)
    assert np.sum(ret) > np.sum(reduced)


def test_min_distance_rgb(legoconverter):
    """check that computation of min distance rgb is ok"""
    a = np.array([[1, 2, 3], [4, 5, 6]])
    colors = np.array([[1, 2, 3], [4, 5, 6]])
    min_d = legoconverter.min_distance_rgb(a, colors)
    assert type(min_d) == np.ndarray
    assert np.sum(min_d) == 6
    assert len(min_d) == 3


def test_min_distance_id(legoconverter):
    """check that computation of min distance id is ok"""
    a = np.array([[1, 2, 3], [4, 5, 6]])
    colors = np.array([[1, 2, 3], [4, 5, 6]])
    min_id = legoconverter.min_distance_id(a, colors)
    assert type(min_id) == np.int64
    assert min_id == 0


def test_filter_dict_with_palette():
    """
    check that the given color palette is filtered with lego colors
    :return:
    """
    cols = LegoConverter.LegoConverter.filter_dict_with_palette('Red')
    assert len(cols) > 1


def test_image_to_bricks(legoconverter):
    """
    check that we are able to generate a dict with
    the processed image displaying the lego result
    and the processed image with the image to display
    """
    res = legoconverter.image_to_bricks(2)
    assert np.sum(res['ids']) > 0
    assert np.sum(res['processed_image_rgb']) > 0
    assert np.sum(res['processed_image_rgb_display'])
