import logging
from flask import Flask, json, render_template, request

from filter_processor.filter_config import from_json
from filter_processor.processor import Processor

from PIL import Image
from io import BytesIO
import base64

app = Flask(__name__)


@app.route('/')
def index():
    log('Index')
    return render_template('app.html')


@app.route('/process', methods=['POST'])
def process():
    log('Processing')

    image = Image.open(request.files['image'])

    log(request.form['options'])

    cfg = from_json(request.form['options'])
    p = Processor(cfg)
    image_out = p.process(image)

    img_str = img_to_b64(image_out)
    data = {'image': str(img_str)}

    response = app.response_class(
        response=json.dumps(data),
        status=200,
        mimetype='application/json'
    )

    return response

@app.after_request
def after_request(response):
    response.headers.add('Access-Control-Allow-Origin', '*')
    response.headers.add('Access-Control-Allow-Headers', 'Content-Type,Authorization')
    response.headers.add('Access-Control-Allow-Methods', 'GET,PUT,POST,DELETE')
    return response


def log(message):
    print(message, flush=True)


def img_to_b64(img: Image) -> str:
    buffered = BytesIO()
    img.save(buffered, format="JPEG")
    return base64.b64encode(buffered.getvalue())
