import pandas as pd

LEGO_BRICK_WIDTH = 9.6
LEGO_BRICK_HEIGHT = 7.8
LEGO_BRICK_RATIO = 9.6 / 7.8

LEGO_COLORS_RAW = pd.read_csv('data/palette.csv', sep=';')
LEGO_COLORS_RAW['size'] = LEGO_COLORS_RAW['size'].apply(lambda x: int(x.split('x')[-1]))
LEGO_COLORS_RAW = LEGO_COLORS_RAW[LEGO_COLORS_RAW.Active == 1]

LEGO_COLORS = (
    LEGO_COLORS_RAW[['id', 'size', 'exact_color', 'Price', 'family_color', 'R', 'G', 'B']]
    .sort_values(by=['size'], ascending=False)
)
# LEGO_COLORS = pd.read_csv('data/palette.csv', sep=';').drop_duplicates(
#     subset=['R', 'G', 'B']
# )
#