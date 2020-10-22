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


### How the image is transformed ?

- The image is loaded in a 3D numpy array
- A LegoConverter is created
- Legoconverter.image_to_bricks function is called with the number of bricks in the X axis (i.e width)
- A dictionnary is returned:
    - ids: 2D array with the brick ids
    - processed_image_rgb: the processed image with one pixel = one lego brick (used to compute the basket of pieces)
    - processed_image_rgb_display: the processed image but having the initial pixels as the original image (used to display in the website)
- The called route only returns processed_image_rgb_display

### How to call the image transformation API ?
Client side code
```
import io


data = {'file': (io.BytesIO(b'some random data'), image_name)}
response = client.post('/api/process_image', data=data)
r = client.get('/api/process_image') #  to create the route with your image name
r = client.get('/api/uploads/<image_name.jpg>)' #  you can load the image as byte stream

```