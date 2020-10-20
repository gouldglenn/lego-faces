import cv2
import numpy as np

from config.lego_variables import LEGO_BRICK_RATIO, LEGO_COLORS


class LegoConverter:
    def __init__(self, original_image: np.ndarray):
        """
        Sets initial attributes
        :param original_image: a 3D numpy array containing RGB channels
         for the image to be processed
        """
        assert len(original_image.shape) == 3  # Must be 3D
        self.original_image = original_image

        self.y_orig, self.x_orig = original_image.shape[:2]
        self.original_image_shape = (self.x_orig, self.y_orig)

        self.transformed_image = None
        self.lego_pieces_array = None
        self.displayed_image = None
        self.active_palette = None
        self.brick_id_to_size = None

    # TODO: implement this function
    def load_image(self, image_id: int, connection_string: str):
        """
        Loads an image from a remote server /
        remote file storage facility / remote URL
        :param image_id:
        :param connection_string:
        :return: a 3D numpy array containing RGB
        channels for the image to be processed
        """
        pass

    def reduce_resolution(self, lego_pieces_width: int):
        """
        Modifies the image resolution so that in the one pixel by lego brick
         remains
        The issue here is that the lego pieces are not squares but
         rectangles.
        If x is the number of lego bricks horizontally and y the bricks
         vertically, then given x we must compute
        y by solving (x * 9.6) / (y * 7.8) = original_width / original_height
        :param lego_pieces_width: the number of bricks as width
        :return: a 3D numpy array containing RGB channels for the resized image
        """
        lego_pieces_height = int(
            (self.y_orig * lego_pieces_width * LEGO_BRICK_RATIO) / self.x_orig
        )
        reshaped_image = cv2.resize(
            self.original_image, (lego_pieces_width, lego_pieces_height)
        )

        return reshaped_image

    def return_to_original_resolution(self, image):
        """
        Post processing function so that the processed image has the same size
        as the original image
        Not calling this function after processing the image will mechanically
        generate very small images
        which can cause problems when trying to display the resulting image
        :param image: image to revert back to original shape
        :return: a 3D numpy array containing RGB channels for the resized image
        """
        return cv2.resize(image, self.original_image_shape)

    @staticmethod
    def min_distance_rgb(array, lego_colors):
        return lego_colors[
            np.argmin(np.sqrt((np.sum(array - lego_colors, axis=1) ** 2)))
        ].astype('uint8')

    @staticmethod
    def min_distance_id(array, lego_colors):
        return np.argmin(np.sqrt((np.sum(array - lego_colors, axis=1) ** 2)))

    def filter_dict_with_palette(self, palette='Blue'):
        uu_palettes = LEGO_COLORS.family_color.unique()
        if palette not in uu_palettes:
            palette = 'Blue'

        filtered_bricks = (
            LEGO_COLORS[LEGO_COLORS.family_color == palette]
        )

        filtered_bricks_dedup = (
            filtered_bricks
            .drop_duplicates(subset=['R', 'G', 'B'])[['R', 'G', 'B']]
            .values
        )

        brick_id_to_sizes = (
            filtered_bricks
            .groupby('exact_color')['size', 'Price']
            .agg(list).to_dict(orient='records')
        )

        self.brick_id_to_size = brick_id_to_sizes
        return filtered_bricks_dedup

    def build_transformed_image(self, lego_pieces_width, palette='Blue'):
        lego_colors_active = self.filter_dict_with_palette(palette)

        reshaped_image = self.reduce_resolution(
            lego_pieces_width=lego_pieces_width)

        processed_image_ids = np.apply_along_axis(
            LegoConverter.min_distance_id,
            2,
            reshaped_image,
            lego_colors=lego_colors_active,
        )

        processed_image_rgb = np.apply_along_axis(
            LegoConverter.min_distance_rgb,
            2,
            reshaped_image,
            lego_colors=lego_colors_active,
        )

        self.active_palette = lego_colors_active
        self.transformed_image = processed_image_rgb
        self.lego_pieces_array = processed_image_ids

    def build_display_image(self):
        if self.transformed_image is None:
            return None
        else:
            processed_image_rgb_display = self.return_to_original_resolution(
                self.transformed_image
            )
        self.displayed_image = processed_image_rgb_display

    def transformed_image_to_basket(self):
        pass
