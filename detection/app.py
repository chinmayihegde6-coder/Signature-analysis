from flask import Flask, render_template, request, jsonify
import os
import cv2
from skimage.metrics import structural_similarity as ssim

app = Flask(__name__)

UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)


def compare_images(img1_path, img2_path):
    try:
        img1 = cv2.imread(img1_path, 0)
        img2 = cv2.imread(img2_path, 0)

        img1 = cv2.resize(img1, (300, 150))
        img2 = cv2.resize(img2, (300, 150))

        score = ssim(img1, img2)

        return round(score * 100, 2)

    except Exception as e:
        print("Error:", e)
        return 0


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/verify_signature", methods=["POST"])
def verify_signature():

    reference = request.files["reference"]
    test = request.files["test"]

    ref_path = os.path.join(UPLOAD_FOLDER, "reference.png")
    test_path = os.path.join(UPLOAD_FOLDER, "test.png")

    reference.save(ref_path)
    test.save(test_path)

    score = compare_images(ref_path, test_path)

    if score >= 80:
        status = "✅ Genuine Signature"
    else:
        status = "❌ Possible Forgery"

    return jsonify({
        "match_score": score,
        "status": status
    })


if __name__ == "__main__":
    app.run(debug=True)