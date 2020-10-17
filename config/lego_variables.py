import pandas as pd

LEGO_BRICK_WIDTH = 9.6
LEGO_BRICK_HEIGHT = 7.8
LEGO_BRICK_RATIO = 9.6 / 7.8

LEGO_COLORS = pd.read_csv('data/palette.csv', sep=';').drop_duplicates(
    subset=['R', 'G', 'B']
)
