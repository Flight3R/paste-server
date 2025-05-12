from flask import Flask, request, redirect, url_for, render_template_string, abort
import os
import random
import string
import json
from datetime import datetime, timedelta
import logging
import sys
sys.path.append('apptools/src') 
from apptools.src.logger import log, logger
from apptools.src.secrets import load_secret, generate_download_token_file, get_filename_from_download_token_file, is_download_token_generated_for_file, get_generated_token, get_tokens_for_files_dict, save_token_to_file, is_directory_empty, is_file_present


if __name__ == '__main__':
    logger.setLevel(logging.DEBUG)


app = Flask(__name__)
app.secret_key = load_secret('APP_KEY')

log(logger.info, 'Server started')

STORAGE_DIR = 'storage'
CONTENT_DIR = 'storage/content'
os.makedirs(STORAGE_DIR, exist_ok=True)
os.makedirs(CONTENT_DIR, exist_ok=True)


FORM_HTML = """
<!doctype html>
<title>Paste Text</title>
<h1>Paste your text</h1>
<form method=post>
  <textarea name=text rows=10 cols=50></textarea><br>
  <button type=submit>Generate link</button>
</form>
"""


LINK_HTML = """
<!doctype html>
<title>Link Generated</title>
<h1>Here is your link:</h1>
<p><a href="{{ url }}">{{ url }}</a></p>
"""


DISPLAY_HTML = """
<!doctype html>
<title>View Text</title>
<h1>Saved Text:</h1>
<textarea readonly rows=10 cols=80 onclick="this.select();">{{ text }}</textarea>
<br>
<button onclick="navigator.clipboard.writeText(document.querySelector('textarea').value)">Copy</button>
"""


EXPIRED_HTML = """
<!doctype html>
<title>Link Expired</title>
<h1>This link has expired.</h1>
"""


NOT_FOUND_HTML = """
<!doctype html>
<title>Link Not Found</title>
<h1>This link does not exist.</h1>
<p>It may have been deleted or never created.</p>
"""


def generate_name(length=5):
    return ''.join(random.choices(string.ascii_letters, k=length))


@app.route('/', methods=['GET', 'POST'])
def index():
    log(logger.debug, sys._getframe().f_code.co_name)
    user_ip = "->".join(request.access_route)
    log(logger.info, 'Site visited', f'{user_ip=}')
    if request.method == 'POST':
        text = request.form.get('text', '')
        if not text.strip():
            log(logger.warning, 'Empty text passed')
            return FORM_HTML + "<p style='color:red;'>Text cannot be empty</p>"
        while True:
            name = generate_name()
            filepath = os.path.join(CONTENT_DIR, name + '.json')
            if not os.path.exists(filepath):
                break
        data = {
            'text': text,
            'timestamp': datetime.utcnow().isoformat()
        }
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f)
        log(logger.info, 'Text saved', f'{name=}')
        return render_template_string(LINK_HTML, url=url_for('view_text', name=name, _external=True))
    return FORM_HTML


@app.route('/<name>')
def view_text(name):
    log(logger.debug, sys._getframe().f_code.co_name)
    filepath = os.path.join(CONTENT_DIR, name + '.json')
    if not os.path.exists(filepath):
        log(logger.error, 'Non existing path visited', f'{name=}')
        return NOT_FOUND_HTML

    with open(filepath, 'r', encoding='utf-8') as f:
        data = json.load(f)

    created_time = datetime.fromisoformat(data['timestamp'])
    if datetime.utcnow() - created_time > timedelta(hours=24):
        log(logger.warning, 'Expired text visited', f'{name=}')
        return EXPIRED_HTML

    log(logger.info, 'Text viewed', f'{name=}')
    return render_template_string(DISPLAY_HTML, text=data['text'])


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8000, debug=True)

