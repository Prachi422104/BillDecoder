from flask import Flask, request, jsonify, render_template
import os
from werkzeug.utils import secure_filename
from utils import extract_from_pdf, extract_from_image, extract_from_url
from ai_module import analyze_bill_text, chat_with_document_context

app = Flask(__name__)

UPLOAD_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'uploads')
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16 MB

os.makedirs(UPLOAD_FOLDER, exist_ok=True)

ALLOWED_EXTENSIONS = {'pdf', 'png', 'jpg', 'jpeg'}

# Map language codes to full English names for the AI prompt
LANGUAGE_NAMES = {
    'en': 'English',
    'hi': 'Hindi',
    'mr': 'Marathi',
    'gu': 'Gujarati',
    'pa': 'Punjabi',
    'es': 'Spanish',
    'fr': 'French'
}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/')
def login():
    return render_template('login.html')

@app.route('/home')
def home():
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def handle_upload():
    profile = request.form.get('profile', 'Salaried Employee')
    url_input = request.form.get('urlInput', '').strip()
    lang_code = request.form.get('language', 'en')
    language = LANGUAGE_NAMES.get(lang_code, 'English')

    extracted_text = None

    if url_input:
        extracted_text = extract_from_url(url_input)
    else:
        if 'fileUpload' not in request.files:
            return jsonify({'error': 'No file or URL provided.'}), 400
        file = request.files['fileUpload']
        if file.filename == '':
            return jsonify({'error': 'No file selected.'}), 400
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(filepath)
            ext = os.path.splitext(filename)[1].lower()
            extracted_text = extract_from_pdf(filepath) if ext == '.pdf' else extract_from_image(filepath, lang_code=lang_code)
            try:
                os.remove(filepath)
            except Exception:
                pass
        else:
            return jsonify({'error': 'Unsupported file type. Use PDF, PNG, or JPG.'}), 400

    if not extracted_text:
        return jsonify({'error': 'Could not extract text from the provided source. Please try another.'}), 400
    if extracted_text.startswith('ERROR:'):
        return jsonify({'error': extracted_text[6:].strip()}), 400

    analysis_result = analyze_bill_text(extracted_text, profile=profile, language=language)
    
    # Send the raw text back so the frontend can store it to maintain chat context
    if isinstance(analysis_result, dict) and "error" not in analysis_result:
        analysis_result["raw_text"] = extracted_text
        
    return jsonify(analysis_result)

@app.route('/reanalyze', methods=['POST'])
def handle_reanalyze():
    profile = request.form.get('profile', 'Salaried Employee')
    lang_code = request.form.get('language', 'en')
    language = LANGUAGE_NAMES.get(lang_code, 'English')
    extracted_text = request.form.get('document_text', '')

    if not extracted_text:
        return jsonify({'error': 'No document text found for reanalysis.'}), 400

    analysis_result = analyze_bill_text(extracted_text, profile=profile, language=language)
    
    if isinstance(analysis_result, dict) and "error" not in analysis_result:
        analysis_result["raw_text"] = extracted_text
        
    return jsonify(analysis_result)

@app.route('/chat', methods=['POST'])
def handle_chat():
    document_text = request.form.get('document_text', '')
    message = request.form.get('message', '')
    lang_code = request.form.get('language', 'en')
    language = LANGUAGE_NAMES.get(lang_code, 'English')

    if not document_text or not message:
        return jsonify({'error': 'Missing document context or message.'}), 400

    reply = chat_with_document_context(document_text, message, language=language)
    return jsonify({'reply': reply})

if __name__ == '__main__':
    app.run(debug=True, port=5000)
