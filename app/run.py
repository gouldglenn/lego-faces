import os

import cv2
import numpy as np
from flask import (Flask, Response, redirect, render_template, request,
                   send_from_directory, url_for)
from PIL import Image
from werkzeug.exceptions import abort
from werkzeug.utils import secure_filename
from app.utils import validate_image
from src.image_processing.LegoConverter import LegoConverter

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 2048 * 2048
app.config['UPLOAD_EXTENSIONS'] = ['.jpg', '.png', '.gif']
app.config['UPLOAD_PATH'] = 'data/uploads/'


@app.route('/')
def index():
    return render_template('index.html', **{'message': 'welcome to legofaces'})


@app.errorhandler(413)
def too_large(e):
    return 'File is too large', 413


@app.route('/process_image', methods=['POST', 'GET'])
def process_image() -> Response:
    if request.method == 'POST':
        uploaded_file = request.files['file']

        if uploaded_file.filename != '':
            file_ext = os.path.splitext(uploaded_file.filename)[1]
            if file_ext not in app.config[
                'UPLOAD_EXTENSIONS'
            ] or file_ext != validate_image(uploaded_file.stream):
                return 'Invalid image', 400
            # Read the image's stream
            nparr = np.frombuffer(uploaded_file.stream.read(), np.uint8)
            converter = LegoConverter(cv2.imdecode(nparr, cv2.IMREAD_COLOR))
            processed_image = converter.image_to_bricks(150)[
                'processed_image_rgb_display'
            ]
            # Save the display image and send bricks order to the user
            Image.fromarray(processed_image).save(
                os.path.join(
                    app.config['UPLOAD_PATH'],
                    secure_filename(uploaded_file.filename)
                )
            )
            return redirect(url_for('process_image'))
    files = os.listdir(app.config['UPLOAD_PATH'])
    return render_template('upload.html', files=files)


@app.route('/uploads/<filename>', methods=['GET'])
def upload(filename):
    root = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        app.config['UPLOAD_PATH'])
    try:
        return send_from_directory(root, secure_filename(filename))
    except FileNotFoundError:
        abort(404)
