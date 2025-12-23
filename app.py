from flask import Flask, render_template, request, send_from_directory, redirect, url_for
import os
import ffmpeg

app = Flask(__name__)

UPLOAD_FOLDER = './uploads'
CONVERTED_FOLDER = './converted'

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(CONVERTED_FOLDER, exist_ok=True)

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/convert', methods=['POST'])
def convert():
    file = request.files['video']
    format_choice = request.form.get('format')

    if file:
        file_path = os.path.join(UPLOAD_FOLDER, file.filename)
        file.save(file_path)

        output_filename = 'converted_' + file.filename
        output_path = os.path.join(CONVERTED_FOLDER, output_filename)

        if format_choice == 'h264':
            codec = 'libx264'
        elif format_choice == 'h265':
            codec = 'libx265'
        else:
            codec = 'libx264'

        try:
            ffmpeg.input(file_path).output(output_path, vcodec=codec, acodec='aac', y=None).run()
        except ffmpeg.Error as e:
            return render_template('error.html', error_message="Ошибка при конвертации")

        os.remove(file_path)

        return render_template('result.html', filename=output_filename)

    return render_template('error.html', error_message="Неверный формат файла")

@app.route('/download/<filename>')
def download(filename):
    return send_from_directory(CONVERTED_FOLDER, filename, as_attachment=True)

if __name__ == '__main__':
    app.run(debug=True)
