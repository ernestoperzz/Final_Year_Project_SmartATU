from fast_alpr import ALPR
from flask import Flask, request, jsonify
from waitress import serve
from PIL import Image
import numpy as np

app = Flask(__name__)

# 1. Load the license plate reader once, when the server starts
alpr = ALPR(
    detector_model="yolo-v9-t-384-license-plate-end2end",  # finds the plate
    ocr_model="global-plates-mobile-vit-v2-model",          # reads the text
)


# 2. Home page: send the HTML file to the browser
@app.route("/")
def home():
    with open("pi/Frontend/index.html") as file:
        return file.read()


# 3. The browser sends an image here, we send back the plates we found
@app.route("/detect", methods=["POST"])
def detect():
    # Open the uploaded image
    image = Image.open(request.files["image_file"].stream).convert("RGB")

    # Turn it into numbers (a numpy array) in BGR colour order, which fast-alpr expects
    frame = np.array(image)[:, :, ::-1].copy()

    # Find and read the plates
    results = alpr.predict(frame)

    # Build a simple list: [x1, y1, x2, y2, plate_text, confidence]
    plates = []
    for r in results:
        box = r.detection.bounding_box
        text = r.ocr.text if r.ocr else ""
        confidence = round(float(r.detection.confidence), 2)
        plates.append([int(box.x1), int(box.y1), int(box.x2), int(box.y2), text, confidence])

    return jsonify(plates)


# 4. Start the web server on port 8080
serve(app, host="0.0.0.0", port=8080)