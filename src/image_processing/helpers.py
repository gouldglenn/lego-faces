import numpy as np
from PIL import Image


def load_pil_image(image_path: str) -> Image:
    im = Image.open(image_path)
    return im


def load_image_as_array(image_path: str) -> np.ndarray:
    im = load_pil_image(image_path)
    f_l = int(im.size[0] / 150) + 1
    f_w = int(9.6 * f_l / 7.8)
    lim_x = int(im.size[0] / f_l) * f_l
    lim_y = int(im.size[1] / f_w) * f_w
    pix = np.asarray(im)
    try:
        pix_sub = pix[:lim_y, :lim_x, :]
        k = pix_sub.reshape(9, 11, 3, 142 * 87)
    except IndexError:
        raise IndexError('Picture size is 0x0')
    return k


def min_distance_rgb(array: np.ndarray, lego_colors: np.ndarray) -> np.ndarray:
    return lego_colors[np.argmin(np.sqrt((
            np.sum(array - lego_colors, axis=1) ** 2)))]


def min_distance_id(array, lego_colors):
    return np.argmin(np.sqrt((np.sum(array - lego_colors, axis=1) ** 2)))
