import os

import cv2
import jsonpickle
import numpy as np
from flask import Flask, Response, render_template, request, url_for

from app.utils import validate_image
from src.image_processing.LegoConverter import LegoConverter

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 2048 * 2048
app.config['UPLOAD_EXTENSIONS'] = ['.jpg', '.png', '.gif']


@app.route('/')
def index():
    return render_template('index.html', **{'message': 'welcome to legofaces'})


@app.route('/api/process_image', methods=['POST', 'GET'])
def process_image() -> Response:
    if request.method == 'POST':
        uploaded_file = request.files['file']
        if uploaded_file.filename != '':
            file_ext = os.path.splitext(uploaded_file.filename)[1]

            if file_ext not in app.config[
                'UPLOAD_EXTENSIONS'
            ] or file_ext != validate_image(uploaded_file.stream):
                return render_template('upload.html',
                                       **{'message': 'wrong file'})
            # Read the image's stream
            nparr = np.frombuffer(uploaded_file.stream.read(), np.uint8)
            # decode image
            img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
            converter = LegoConverter(img)
            processed_image = converter.image_to_bricks(150)
            response_pickled = jsonpickle.encode(
                {
                    'data': processed_image,
                    'message': 'image received. size={}x{}'.format(
                        img.shape[1], img.shape[0]
                    ),
                }
            )
            # Return the display image and bricks order to the user
        return Response(
            response=response_pickled, status=200, mimetype='application/json'
        )
    # Return the upload page if get request
    return render_template('upload.html')


with app.test_request_context():
    print(url_for('index'))
    print(url_for('process_image'))
