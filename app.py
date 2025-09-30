from flask import Flask, render_template, send_file, request, redirect, url_for, flash
import os
import zipfile
import shutil
import subprocess
import sys

app = Flask(__name__)
app.secret_key = 'dev-secret'

ROOT = os.path.dirname(__file__)
TEMPLATE_PDF = os.path.join(ROOT, 'handwriting_template.pdf')

UPLOAD_DIR = os.path.join(ROOT, 'uploaded')
os.makedirs(UPLOAD_DIR, exist_ok=True)


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/download-template')
def download_template():
    if not os.path.exists(TEMPLATE_PDF):
        # generate if missing
        subprocess.run([sys.executable, os.path.join(ROOT, 'generate_template.py')])
    return send_file(TEMPLATE_PDF, as_attachment=True)


@app.route('/upload', methods=['POST'])
def upload():
    # accept a zip of images or multiple files
    files = request.files.getlist('files')
    if not files:
        flash('No files uploaded', 'warning')
        return redirect(url_for('index'))
    # clear upload dir
    shutil.rmtree(UPLOAD_DIR)
    os.makedirs(UPLOAD_DIR, exist_ok=True)

    for f in files:
        fname = f.filename
        if not fname:
            continue
        path = os.path.join(UPLOAD_DIR, fname)
        f.save(path)
        # if zip, extract
        if zipfile.is_zipfile(path):
            with zipfile.ZipFile(path, 'r') as z:
                z.extractall(UPLOAD_DIR)
            os.remove(path)

    # move extracted images to handwriting_samples
    dst = os.path.join(ROOT, 'handwriting_samples')
    if os.path.exists(dst):
        shutil.rmtree(dst)
    shutil.copytree(UPLOAD_DIR, dst)

    flash('Files uploaded. Run the pipeline to generate the font.', 'success')
    return redirect(url_for('index'))


@app.route('/run', methods=['POST'])
def run_pipeline():
    # run build_pipeline.py
    proc = subprocess.run([sys.executable, os.path.join(ROOT, 'build_pipeline.py')])
    if proc.returncode == 0:
        flash('Pipeline completed (check output_fonts/)', 'success')
    else:
        flash('Pipeline finished with warnings/errors. Check console output.', 'warning')
    return redirect(url_for('index'))


@app.route('/logs')
def logs():
    log_path = os.path.join(ROOT, 'pipeline.log')
    if not os.path.exists(log_path):
        return render_template('logs.html', content='No logs yet.')
    with open(log_path, 'r', encoding='utf-8') as f:
        content = f.read()
    return render_template('logs.html', content=content)


@app.route('/download-font')
def download_font():
    path = os.path.join(ROOT, 'output_fonts', 'handwriting-processed.ttf')
    if not os.path.exists(path):
        path = os.path.join(ROOT, 'output_fonts', 'handwriting.ttf')
    if not os.path.exists(path):
        flash('No generated font found. Run the pipeline first.', 'warning')
        return redirect(url_for('index'))
    return send_file(path, as_attachment=True)


@app.route('/download-package')
def download_package():
    zip_path = os.path.join(ROOT, 'output_fonts', 'handwriting_package.zip')
    if os.path.exists(zip_path):
        return send_file(zip_path, as_attachment=True)
    # fallback to single font if package missing
    return download_font()


if __name__ == '__main__':
    app.run(port=5000, debug=True)
