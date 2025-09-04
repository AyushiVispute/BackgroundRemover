import os
from rembg import remove, new_session
from PIL import Image
from werkzeug.utils import secure_filename
from flask import Flask, request, render_template

# Config
UPLOAD_FOLDER = 'static/uploads'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'webp'}

# Create static/uploads folder if not exists
if not os.path.exists('static'):
    os.mkdir('static')
if not os.path.exists(UPLOAD_FOLDER):
    os.mkdir(UPLOAD_FOLDER)

app = Flask(__name__)
app.config['SEND_FILE_MAX_AGE_DEFAULT'] = 0
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.secret_key = "secret_key"

# Load rembg session once (⚡ faster!)
session = new_session()

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def remove_background(input_path, output_path):
    input_img = Image.open(input_path)
    output = remove(input_img, session=session)
    output.save(output_path)

@app.route("/")
def home():
    return render_template('index.html')

@app.route('/remback', methods=['POST'])
def remback():
    if 'file' not in request.files:
        return "No file uploaded!"

    file = request.files['file']
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        save_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(save_path)

        # Create output filename
        rembg_img_name = filename.rsplit('.', 1)[0] + "_rembg.png"
        output_path = os.path.join(app.config['UPLOAD_FOLDER'], rembg_img_name)

        # Remove background
        remove_background(save_path, output_path)

        return render_template('index.html',
                               org_img_name=filename,
                               rembg_img_name=rembg_img_name)
    return "Invalid file format!"

if __name__ == '__main__':
    app.run(debug=True)
