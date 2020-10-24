import os
from datetime import datetime

import cv2
import numpy as np
from flask import Flask, redirect, render_template, request, url_for
from google.cloud import datastore, storage
from PIL import Image

from app.utils import validate_image
from src.image_processing.LegoConverter import LegoConverter

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 2048 * 2048
app.config['UPLOAD_EXTENSIONS'] = ['.jpg', '.png', '.gif']
app.config['UPLOAD_PATH'] = 'data/uploads'

CLOUD_STORAGE_BUCKET = os.environ.get('DATASTORE_DATASET')


@app.route('/')
def index():
    return render_template('index.html', **{'message': 'welcome to legofaces'})


@app.errorhandler(413)
def too_large(e) -> tuple:
    return 'File is too large', 413


@app.route('/process_image', methods=['POST', 'GET'])
def process_image() -> tuple:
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

            # Create a Cloud Storage client.
            storage_client = storage.Client()
            # Get the bucket that the file will be uploaded to.
            bucket = storage_client.get_bucket(CLOUD_STORAGE_BUCKET)
            Image.fromarray(processed_image).save(
                '/tmp/' + uploaded_file.filename
            )
            blob = bucket.blob(uploaded_file.filename)

            with open('/tmp/' + uploaded_file.filename, 'rb') as f:
                blob.upload_from_file(f)
            blob.make_public()
            # Construct the new entity using the key.
            # Set dictionary values for entity
            # keys blob_name, storage_public_url, timestamp, and joy.
            datastore_client = datastore.Client()
            key = datastore_client.key(
                'processed_image', uploaded_file.filename
            )
            entity = datastore.Entity(key)
            entity['blob_name'] = blob.name
            entity['image_public_url'] = blob.public_url
            entity['timestamp'] = datetime.now()
            # Save the new entity to Datastore.
            datastore_client.put(entity)
            return redirect(url_for('process_image'))

    datastore_client = datastore.Client()
    # Use the Cloud Datastore client to fetch information from Datastore about
    # each photo.
    query = datastore_client.query(kind='processed_image')
    processed_images = list(query.fetch())
    return render_template('upload.html', files=processed_images)
