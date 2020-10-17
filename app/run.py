import sys

import cv2
import jsonpickle
import numpy as np

sys.path = [""] + sys.path
from flask import Flask, Response, jsonify, render_template, request, url_for

from src.image_processing.LegoConverter import LegoConverter

app = Flask(__name__)


@app.route("/")
def index():
    return render_template("index.html", **{"message": "welcome to legofaces"})


@app.route("/api/process_image", methods=["POST"])
def process_image():
    r = request
    # convert string of image data to uint8
    nparr = np.frombuffer(r.data, np.uint8)
    # decode image
    img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
    converter = LegoConverter(img)
    processed_imaged = converter.image_to_bricks(150)

    response = {
        "message": "image received. size={}x{}".format(img.shape[1], img.shape[0])
    }
    # encode response using jsonpickle
    response_pickled = jsonpickle.encode(response)

    return Response(response=response_pickled, status=200, mimetype="application/json")


with app.test_request_context():
    print(url_for("index"))
    print(url_for("process_image"))

if __name__ == "__main__":
    app.run(debug=True)
