### How to transform an image ?

- Load an image in a 3D numpy array
- Create a LegoConverter 
- Call the  image_to_bricks function by inputting the number of bricks you need in the X axis (i.e width)
- A dictionnary is returned:
    - ids: 2D array with the brick ids
    - processed_image_rgb: the processed image with one pixel = one lego brick (used to compute the basket of pieces)
    - processed_image_rgb_display: the processed image but having the initial pixels as the original image (used to display in the website)


