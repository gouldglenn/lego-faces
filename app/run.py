import json
import os
from datetime import datetime
from functools import wraps

import cv2
import firebase_admin
import numpy as np
import pyrebase
from firebase_admin import auth, credentials
from flask import Flask, redirect, render_template, request, session, url_for
from google.cloud import datastore, storage
from PIL import Image

from app.utils import validate_image
from src.image_processing.LegoConverter import LegoConverter

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 2048 * 2048
app.config['UPLOAD_EXTENSIONS'] = ['.jpg', '.png', '.gif']
app.config['UPLOAD_PATH'] = 'data/uploads'
app.config['SECRET_KEY'] = 'legobouenzkeyHAHA'

CLOUD_STORAGE_BUCKET = os.environ.get('DATASTORE_DATASET')

#  Connect to firebase
cred = credentials.Certificate('fbadmin.json')
firebase = firebase_admin.initialize_app(cred)
pb = pyrebase.initialize_app(json.load(open('firebase_config.json')))


def check_token(f):
    @wraps(f)
    def wrap(*args, **kwargs):
        if not session['user']:
            return redirect(url_for('not_authenticated'))
        try:
            user = auth.verify_id_token(session['token'])
            request.user = user
        except Exception:
            return {'message': 'Invalid token provided.'}, 400
        return f(*args, **kwargs)

    return wrap


@app.route('/not_authenticated')
def not_authenticated():
    """
    Redirect here if the user tries to acces a page without being
    authenticated
    """
    return render_template('not_authenticated.html')


@app.errorhandler(404)
def page_not_found(e):
    return render_template('404.html'), 404


@app.route('/logout')
def logout():
    session.pop('user', None)
    session.pop('token', None)
    return redirect(url_for('authenticate'))


# Api route to authenticate a user
@app.route('/authentication', methods=['POST', 'GET'])
def authenticate():
    if request.method == 'GET':
        return render_template('authentication.html')
    else:
        if request.form.get('signin') == 'signin':
            email = request.form.get('email')
            password = request.form.get('password')
            try:
                user = pb.auth().sign_in_with_email_and_password(
                    email, password
                )
                session['user'] = user['email']
                session['token'] = user['idToken']
                return redirect(url_for('process_image'))
            except Exception:
                return {'message': 'There was an error logging in'}, 400
        elif request.form.get('signup') == 'signup':
            email = request.form.get('email')
            password = request.form.get('password')
            if email is None or password is None:
                return render_template(
                    'authentication.html',
                    **{
                        'message': 'Erreur, email ou mot de\
                                                passe manquant'
                    }
                )
            try:
                user = auth.create_user(email=email, password=password)
                return render_template(
                    'authentication.html',
                    **{
                        'message': 'Votre compte a\
                                        été créé, vous pouvez vous connecter'
                    }
                )
            except Exception:
                return render_template(
                    'authentication.html',
                    **{
                        'message': 'Erreur\
                                        lors de la création du compte'
                    }
                )
        else:
            return {'message': "Erreur lors de l'authentification"}, 400


@app.route('/')
def index():
    return render_template('index.html', **{'message': 'welcome to legofaces'})


@app.errorhandler(413)
def too_large(e) -> tuple:
    return 'File is too large', 413


@app.route('/process_image', methods=['POST', 'GET'])
@check_token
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
            entity['user'] = session['user']
            # Save the new entity to Datastore
            datastore_client.put(entity)
            return redirect(url_for('process_image'))

    datastore_client = datastore.Client()
    # Use the Cloud Datastore client to fetch information from Datastore about
    # each photo.
    query = datastore_client.query(kind='processed_image')
    query.add_filter('user', '=', session['user'])
    processed_images = list(query.fetch())
    return render_template('upload.html', files=processed_images)
