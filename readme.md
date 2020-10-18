### How to run the app ? 
First install the project as a package:
```
pip3 install -e .
```
Then add the entrypoint to env variables
```
export FLASK_APP=app/run.py 
```
Run the project
```
flask run
```


### How to transform an image ?

- Load an image in a 3D numpy array
- Create a LegoConverter 
- Call the  image_to_bricks function by inputting the number of bricks you need in the X axis (i.e width)
- A dictionnary is returned:
    - ids: 2D array with the brick ids
    - processed_image_rgb: the processed image with one pixel = one lego brick (used to compute the basket of pieces)
    - processed_image_rgb_display: the processed image but having the initial pixels as the original image (used to display in the website)


### How to call the image transformation API ?
Client side code
```
import cv2

url = 'http://127.0.0.1:5000/api/process_image'

content_type = 'image/jpeg'
headers = {'content-type': content_type}

img = cv2.imread('sample_image/test.jpg')
# encode image as jpeg
_, img_encoded = cv2.imencode('.jpg', img)

r = requests.post(url, data=img_encoded.tostring(), headers=headers)
print(r.content)
```