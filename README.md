# 🏛️ AI Bill Decoder: Policy Explainer for Citizens

**AI Bill Decoder** is a premium, AI-powered web application designed to bridge the gap between complex government legalese and everyday citizens. Whether it breaks down a dense 100-page agricultural bill, a new tax policy, or an intricate insurance document, Bill Decoder transforms obfuscated text into clear, dynamic, and localized insights in seconds!

---

## 🌟 Application Workflow (How it Works)

The application follows a seamless, user-centric workflow:
1. **Profile Setup**: You arrive at the welcome screen, select your preferred language (from 7 options), and tell the app "who you are" (e.g., Farmer, Student, Salaried Employee, or Small Business Owner).
2. **Uploading**: You upload a government document via PDF dropzone, an Image format (for Optical Character Recognition of handwriting/scans), or by pasting a URL.
3. **Extraction & Processing**: The backend extracts the raw text natively or uses Tesseract OCR (with dynamic multi-language visual scanning). It intercepts this text and feeds it to the **Llama-3.3-70b AI Model**.
4. **Insights Dashboard generation**: The app generates a dynamic glassmorphism dashboard containing:
   - Evaluated **AI Accuracy Score** 
   - A visual **Impact Breakdown** (Positive, Neutral, Negative colored bars)
   - **Executive Summaries** tailored explicitly to your User Profile.
   - Specific groups of people who **Benefit** and those who **Lose**.
   - Identified **Risks & Loopholes**.
5. **Interactive Exploration**:
   - **Auto-translate**: Swap languages on the sidebar and watch the dashboard magically translate instantly without re-uploading!
   - **Chatbot & Voice**: Open the floating assistant and type or speak custom questions. The AI will answer them strictly based on your provided document.
   - **Ask a Lawyer**: Click a button to simulate forwarding your brief to a legal expert.
   - **Download PDF**: Snapshot the entire analysis into a beautifully formatted, printer-ready A4 PDF report with a single click.

---

## 🛠️ The Tech Stack

This project was built using a lightweight yet incredibly powerful and modern tech stack:

### Frontend (Client-Side)
- **Vanilla HTML/CSS/JavaScript**: Built without heavy frontend frameworks to ensure blazing fast loading speeds and maximum flexibility.
- **Glassmorphism Design**: Custom CSS providing a stunning, translucent deep-sea aesthetic with vibrant gradient bubbles and smooth micro-animations.
- **Web Speech API**: Integrated natively for voice-to-text recognition in the chatbot.
- **html2pdf.js**: A client-side library used to dynamically construct pristine, multipage, black-and-white A4 PDF reports instantly from the browser.

### Backend (Server-Side)
- **Python & Flask**: The lightweight WSGI web application framework routing text and file uploads safely.
- **Tesseract OCR / pytesseract**: Advanced Optical Character Recognition engine. It is dynamically configured to pull all historically installed language data packs on your machine to scan mixed-language images (e.g., scanning Marathi/English/Gujarati simultaneously).
- **pdfplumber & BeautifulSoup4**: Used for native digital PDF parsing and web-scraping article URLs seamlessly.

### Artificial Intelligence Foundation
- **Groq API Processor**: Utilizes the insanely fast Groq LPU inference engine.
- **Llama-3.3-70b-versatile**: The open-weight Large Language Model doing the actual heavy lifting. It executes complex System Prompts to enforce strictly structured JSON output, translating dense legal documents into localized JSON datasets dynamically.

---

## 🚀 Installation & Setup

### 1. Requirements
- **Python 3.8+**
- **Tesseract-OCR:** Required for reading text from scanned images. ([Windows Download](https://github.com/UB-Mannheim/tesseract/wiki)).

### 2. Environment Setup
```bash
git clone <your-repo-link>
cd billdecoder
python -m venv venv

# On Windows:
.\venv\Scripts\activate
# On Mac/Linux:
source venv/bin/activate

pip install -r requirements.txt
```

### 3. Configuration (`.env`)
Create a `.env` file in the root directory:
```env
# Get your lightning-fast inference key at https://console.groq.com/
OPENAI_API_KEY=your_groq_api_key_here

# Path to your Tesseract executable
TESSERACT_CMD=C:\Program Files\Tesseract-OCR\tesseract.exe
```

### 4. Run the Engine
```bash
python app.py
```
Then open `http://127.0.0.1:5000` in your browser!

