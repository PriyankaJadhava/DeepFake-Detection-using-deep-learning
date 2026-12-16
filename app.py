import os
import base64
import sqlite3
from datetime import datetime
from flask import Flask, render_template, request

import tensorflow as tf
from image_test import process_image
from video_test import process_video

# Hide TensorFlow INFO & WARNING logs
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '2'

# Create DB if not exists
connection = sqlite3.connect('user_data.db')
cursor = connection.cursor()
cursor.execute("""CREATE TABLE IF NOT EXISTS user(
    name TEXT,
    password TEXT,
    mobile TEXT,
    email TEXT
)""")
connection.close()

app = Flask(__name__)

# ------------------ HELPER ------------------
def format_result(res):
    """Format detection result for display."""
    res_str = str(res).lower()

    if "error" in res_str:
        return "Error during detection."

    # Return formatted version directly
    return res


# ------------------ ROUTES ------------------

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/home')
def home():
    return render_template('home.html')

@app.route('/userlog', methods=['GET', 'POST'])
def userlog():
    if request.method == 'POST':
        connection = sqlite3.connect('user_data.db')
        cursor = connection.cursor()

        name = request.form['name']
        password = request.form['password']

        query = "SELECT name, password FROM user WHERE name = ? AND password = ?"
        cursor.execute(query, (name, password))
        result = cursor.fetchall()
        connection.close()

        if len(result) == 0:
            return render_template('index.html', msg='Sorry, Incorrect Credentials Provided, Try Again')
        else:
            return render_template('home.html')

    return render_template('index.html')


@app.route('/userreg', methods=['GET', 'POST'])
def userreg():
    if request.method == 'POST':
        connection = sqlite3.connect('user_data.db')
        cursor = connection.cursor()

        name = request.form['name']
        password = request.form['password']
        mobile = request.form['phone']
        email = request.form['email']

        cursor.execute("INSERT INTO user VALUES (?, ?, ?, ?)", (name, password, mobile, email))
        connection.commit()
        connection.close()

        return render_template('index.html', msg='Successfully Registered')

    return render_template('index.html')


@app.route('/detection')
def detection():
    return render_template('testimage.html')


@app.route('/testimage', methods=['GET', 'POST'])
def testimage():
    if request.method == 'POST':
        src = "static/imgs/" + request.form['src']
        out = "static/testimage_output/output.jpg"

        resu = process_image(src, out)
        resu = format_result(resu)

        return render_template('testimage.html', result=resu, inputimage=src, outputimage=out)
    return render_template('testimage.html')


@app.route('/testvideo', methods=['GET', 'POST'])
def testvideo():
    if request.method == 'POST':
        src = "static/videos/" + request.form['src']
        out = "static/testvideo_output/output.mp4"

        res = process_video(src, out)
        res = format_result(res)

        return render_template('testvideo.html', result=res, inputvideo=src, outputvideo=out)
    return render_template('testvideo.html')


# --------- LIVE CAMERA CAPTURE ---------
@app.route('/livecamera')
def livecamera():
    return render_template('livecamera.html')


@app.route('/capture_image', methods=['POST'])
def capture_image():
    data = request.form['image']
    image_data = data.split(",")[1]

    if not os.path.exists("static/captured"):
        os.makedirs("static/captured")

    filename = f"static/captured/capture_{datetime.now().strftime('%Y%m%d_%H%M%S')}.jpg"
    with open(filename, "wb") as f:
        f.write(base64.b64decode(image_data))

    out = "static/captured/output.jpg"

    # Optional: basic noise reduction before detection
    import cv2
    img = cv2.imread(filename)
    if img is not None:
        img = cv2.GaussianBlur(img, (3, 3), 0)
        cv2.imwrite(filename, img)

    resu = process_image(filename, out)
    resu = format_result(resu)

    return render_template(
        "livecamera.html",
        result=resu,
        inputimage=filename,
        outputimage=out
    )


@app.route('/logout')
def logout():
    return render_template('index.html')


if __name__ == "__main__":
    app.run(debug=True, use_reloader=False)
