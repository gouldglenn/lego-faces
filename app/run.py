from flask import Flask, jsonify, render_template, request, url_for
from PIL import Image

app = Flask(__name__)


@app.route('/')
def index():
    return render_template('index.html', **{'message': 'welcome to legofaces'})


@app.route('/api/process_image', methods=['POST'])
def process_image():
    file = request.files['image']
    # Read the image via file.stream
    img = Image.open(file.stream)
    return jsonify({'msg': 'success', 'size': [img.width, img.height]})


with app.test_request_context():
    print(url_for('index'))
    print(url_for('process_image'))

if __name__ == '__main__':
    app.run(debug=True)
