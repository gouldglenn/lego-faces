import cv2
import numpy as np
import pytest
from src.image_processing import LegoConverter

sample_image = 'sample_image/test.jpg'

pixels = np.array(
    [
        [[246,  84, 124],
         [103, 165, 194],
         [145, 155, 133],
         [146, 141,  19]],

        [[42, 142,  76],
         [219, 212,  99],
         [92,  22, 106],
         [89, 219, 169]],

        [[170, 188, 158],
         [39,  21,  89],
         [147, 192, 112],
         [161, 223, 173]],

        [[163, 125,  63],
         [20,  17,  52],
         [17,  72, 113],
         [191, 182, 118]],

        [[203, 246, 238],
         [212,  24, 114],
         [17,  66,  90],
         [200,  60, 139]]], dtype='uint8')

color = np.array(
    [[71,   7,   7],
     [32, 119, 199],
     [71,   7,   7],
     [18, 179, 199],
     [18, 179, 199]], dtype='uint8')


lego_bricks_width = 150


palette = 'black_and_white'


@pytest.fixture
def legoconverter():
    return LegoConverter.LegoConverter(cv2.imread(sample_image))


def test_reduce_resolution(legoconverter):
    """check that image resolution reduction is correctly working"""
    reshaped = legoconverter.reduce_resolution(200)
    assert reshaped.shape[0] <= legoconverter.y_orig
    assert reshaped.shape[1] <= legoconverter.x_orig


def test_return_to_original_resolution(legoconverter):
    """check that image resizing to original is working"""
    reduced = pixels
    ret = legoconverter.return_to_original_resolution(reduced)
    assert ret.shape[0] == legoconverter.y_orig
    assert ret.shape[1] == legoconverter.x_orig
    assert len(ret.shape) == 3


def test_min_distance_rgb(legoconverter):
    """check that computation of min distance rgb is ok"""
    sub_pix = pixels[:1, :1, :]
    min_rgb = legoconverter.min_distance_rgb(sub_pix, color)
    assert np.array_equal(min_rgb, np.array([32, 119, 199], dtype='uint8'))


def test_min_distance_id(legoconverter):
    """check that computation of min distance id is ok"""
    sub_pix = pixels[:1, :1, :]
    min_id = legoconverter.min_distance_id(sub_pix, color)
    assert min_id == 1


def test_filter_dict_with_palette():
    """
    check that the given color palette is filtered with lego colors
    :return:
    """
    cols = LegoConverter.LegoConverter.filter_dict_with_palette(palette)
    assert len(cols) > 1


def test_image_to_bricks(legoconverter):
    """
    check that we are able to generate a dict with
    the processed image displaying the lego result
    and the processed image with the image to display
    """
    res = legoconverter.build_transformed_image(lego_bricks_width)
    assert res.get('processed_image_rgb').shape[1] == lego_bricks_width
    assert np.sum(res['ids']) > 0
    assert np.sum(res['processed_image_rgb']) > 0
    assert np.sum(res['processed_image_rgb_display']) > 0
