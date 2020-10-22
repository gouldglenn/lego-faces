import cv2
import numpy as np
from bisect import bisect_right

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
        self.unique_colors = None
        self.lego_index_to_rgb = None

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

        filtered_palette = LEGO_COLORS[LEGO_COLORS.family_color == palette]

        brick_id_to_sizes = (
            filtered_palette
            .groupby('exact_color')['size', 'Price']
            .agg(list)  # .to_dict(orient='records')
        )

        brick_color_rgb = (
            filtered_palette
            .drop_duplicates(subset=['R', 'G', 'B'])
            .set_index('exact_color')  # .to_dict(orient='records')
        )

        brick_sizes_rgb = brick_id_to_sizes.merge(brick_color_rgb[['R', 'G', 'B']], on='exact_color')
        brick_sizes_rgb['color'] = brick_sizes_rgb.index

        filtered_bricks_dedup = brick_sizes_rgb[['R', 'G', 'B']].values

        brick_id_to_sizes = brick_sizes_rgb[['color', 'size', 'Price']].to_dict(orient='records')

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
        self.unique_colors = np.unique(processed_image_ids)
        self.map_lego_pieces_id_to_lego_color()

    def build_display_image(self):
        if self.transformed_image is None:
            return None
        else:
            processed_image_rgb_display = self.return_to_original_resolution(
                self.transformed_image
            )
        self.displayed_image = processed_image_rgb_display

    def map_lego_pieces_id_to_lego_color(self):
        index_col_dict = {}
        for u in self.unique_colors:
            i_where, j_where = np.where(self.lego_pieces_array == u)
            i, j = i_where[0], j_where[0]
            rgb = self.transformed_image[i, j, :]
            index_col_dict[u] = list(rgb)
        self.lego_index_to_rgb = index_col_dict

    def retrieve_technical_columns_from_image(self, row_colors):
        """
        Computes three elements:
        - The absolute index in the image row at every breakpoint
        - The value of the color before every breakpoint
        - The number of bricks to use for the color before every breakpoint
        :param row_colors: One row of the transformed image
        :return: Three technical columns used to divide the transformed image into lego bricks
        """
        row_length = self.transformed_image.shape[1]
        breakpoint_index = np.argwhere(np.abs(np.diff(row_colors)) > 0).ravel()
        nb_breakpoints = len(breakpoint_index)
        row_breakpoints_index = np.insert(breakpoint_index, nb_breakpoints, row_length - 1)

        row_number_bricks_by_color = np.diff(np.unique(np.insert(row_breakpoints_index + 1, 0, 0)))

        row_breakpoint_values = row_colors[row_breakpoints_index]

        assert row_number_bricks_by_color.sum() == row_length

        return row_number_bricks_by_color, row_breakpoint_values, row_breakpoints_index

    def initialize_lego_bricks_basket(self):
        """
        Sets the lego_pieces_basket attribute
        :return: None
        """
        current_pieces = {
            u: {
                x: 0 for x in self.brick_id_to_size[u].get('size')}
            for u in self.unique_colors
        }

        return current_pieces

    # TODO: create some tests on the resulting_row varialbe (to compare transformed image to lego image)
    def add_pieces_to_basket(self,
                             row_number_bricks_by_color,
                             row_breakpoint_values,
                             row_breakpoints_index,
                             current_pieces,
                             current_price
                             ):
        """
        Updates the current_pieces (basket of pieces) and current_price after processing one row of the
        transformed image using technical information in this row (provided as parameters, see below)
        :param row_number_bricks_by_color:
        :param row_breakpoint_values:
        :param row_breakpoints_index:
        :param current_pieces:
        :param current_price:
        :return: Updated price and dictionary (basket of pieces) after processing the row
        """
        # resulting_row = []
        row_location = 0  # Index of the row that we have filled with bricks
        color_iterator_index = 0  # Index of the breakpoint in the row that we have covered
        horizontal_shape = row_breakpoints_index[-1]
        while row_location < horizontal_shape:
            index = row_breakpoint_values[color_iterator_index]
            number = row_number_bricks_by_color[color_iterator_index]
            keep_cutting = True
            sizes = self.brick_id_to_size[index].get('size')
            prices = self.brick_id_to_size[index].get('Price')
            remaining_pieces = number
            i = 0

            while keep_cutting:

                try:
                    cut_candidate_index = np.argwhere(sizes <= remaining_pieces).ravel()[0]
                    cut_candidate = sizes[cut_candidate_index]
                    price_candidate = prices[cut_candidate_index]
                    candidate_pieces = remaining_pieces // cut_candidate
                    increment_pieces = candidate_pieces * cut_candidate

                except IndexError:  # An error is raised typically when the lego color has no size equal to 1
                    cut_candidate_index = -1
                    cut_candidate = sizes[cut_candidate_index]
                    price_candidate = prices[cut_candidate_index]
                    candidate_pieces = 1
                    increment_pieces = candidate_pieces * cut_candidate

                row_location += increment_pieces
                current_pieces[index][cut_candidate] = current_pieces[index][cut_candidate] + candidate_pieces
                current_price += candidate_pieces * price_candidate

                remaining_pieces -= increment_pieces
                keep_cutting = remaining_pieces > 0

                color_iterator_index = bisect_right(row_breakpoints_index, row_location)

                # rgb_append = self.lego_index_to_rgb.get(index)
                # resulting_row += rgb_append * increment_pieces  # RGB broadcasting by number of pieces
                i += 1

        # TODO : do not force the resulting row to be equal to image size
        # resulting_row = np.array(resulting_row).reshape((1, -1, 3))[:, :horizontal_shape, :]
        return current_pieces, current_price  # resulting_row

    def transformed_image_to_basket(self):
        """
        Creates a Lego Basket out of the transformed image using the colors selected by the user
        :return: The LegoBasket and
        """
        current_pieces = self.initialize_lego_bricks_basket()
        price = 0
        for row in self.lego_pieces_array:
            numbers, values, index = self.retrieve_technical_columns_from_image(row)

            current_pieces, price = self.add_pieces_to_basket(
                numbers,
                values,
                index + 1,
                current_pieces,
                price
            )

        return current_pieces, price

    @staticmethod
    def count_pixels_in_lego_basket(dict_pieces):
        """
        Given a Lego Basket,
        :param dict_pieces:
        :return:
        """
        all_pixels = 0
        for k, v in dict_pieces.items():
            for kk, vv in v.items():
                all_pixels += kk * vv
        return all_pixels
