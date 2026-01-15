# Fashion Attribute Extraction Platform

A production-ready AI platform for extracting structured attributes from fashion product images. Built with Flask, Google Gemini AI, and a modern web interface.

## 🎯 Features

- **Single Image Processing**: Upload and extract attributes from individual dress images
- **Batch Processing**: Process multiple images simultaneously
- **RESTful API**: Full API support for integration with other applications
- **Modern UI**: Beautiful, responsive web interface with drag-and-drop support
- **Strict Schema Validation**: Ensures output matches exact JSON schema requirements
- **Production-Ready Prompt**: Designed to minimize hallucinations and enforce strict attribute extraction

## 📋 Prerequisites

- Python 3.8 or higher
- Google Gemini API Key ([Get one here](https://makersuite.google.com/app/apikey))
- pip (Python package manager)

## 🚀 Quick Start

### Local Development

### 1. Clone or Navigate to the Project

```bash
cd gen-image
```

### 2. Create Virtual Environment (Recommended)

**Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

**Linux/Mac:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Set Environment Variable

**Windows (PowerShell):**
```powershell
$env:GEMINI_API_KEY="your-api-key-here"
```

**Windows (CMD):**
```cmd
set GEMINI_API_KEY=your-api-key-here
```

**Linux/Mac:**
```bash
export GEMINI_API_KEY="your-api-key-here"
```

### 5. Run the Application

```bash
python app.py
```

The application will start on `http://localhost:5000`

### Deploy to Render (Production)

See [DEPLOYMENT.md](DEPLOYMENT.md) for detailed instructions.

**Quick Deploy Steps:**
1. Push your code to GitHub/GitLab/Bitbucket
2. Sign up at [render.com](https://render.com)
3. Create a new Web Service
4. Connect your repository
5. Set environment variable: `GEMINI_API_KEY`
6. Deploy!

Your app will be live at `https://your-app-name.onrender.com`

## 🌐 Usage

### Web Interface

1. Open your browser and navigate to `http://localhost:5000`
2. Choose between **Single Image** or **Multiple Images** mode
3. Upload image(s) by clicking the upload area or dragging and dropping
4. Click **Extract Attributes** to process
5. View the JSON results and download if needed

### API Endpoints

#### 1. Single Image Extraction

**Endpoint:** `POST /api/extract`

**Request:**
```bash
curl -X POST http://localhost:5000/api/extract \
  -F "image=@path/to/dress.jpg"
```

**Response:**
```json
{
  "success": true,
  "data": {
    "category": "dress",
    "length": "midi",
    "silhouette": "fitted",
    "neckline": "square",
    "sleeves_or_straps": "short sleeves",
    "fabric": "",
    "embellishments": [],
    "back_style": "",
    "occasion": ""
  }
}
```

#### 2. Batch Image Extraction

**Endpoint:** `POST /api/extract-batch`

**Request:**
```bash
curl -X POST http://localhost:5000/api/extract-batch \
  -F "images=@dress1.jpg" \
  -F "images=@dress2.jpg" \
  -F "images=@dress3.jpg"
```

**Response:**
```json
{
  "success": true,
  "results": [
    {
      "filename": "dress1.jpg",
      "success": true,
      "error": null,
      "data": {
        "category": "dress",
        "length": "midi",
        ...
      }
    },
    ...
  ],
  "total": 3,
  "successful": 3
}
```

#### 3. Health Check

**Endpoint:** `GET /api/health`

**Response:**
```json
{
  "status": "healthy",
  "service": "Fashion Attribute Extraction API"
}
```

### Python Example

```python
import requests

# Single image
with open('dress.jpg', 'rb') as f:
    response = requests.post(
        'http://localhost:5000/api/extract',
        files={'image': f}
    )
    print(response.json())

# Batch images
files = [
    ('images', open('dress1.jpg', 'rb')),
    ('images', open('dress2.jpg', 'rb')),
]
response = requests.post(
    'http://localhost:5000/api/extract-batch',
    files=files
)
print(response.json())
```

### JavaScript Example

```javascript
// Single image
const formData = new FormData();
formData.append('image', fileInput.files[0]);

fetch('http://localhost:5000/api/extract', {
    method: 'POST',
    body: formData
})
.then(response => response.json())
.then(data => console.log(data));

// Batch images
const formData = new FormData();
Array.from(fileInput.files).forEach(file => {
    formData.append('images', file);
});

fetch('http://localhost:5000/api/extract-batch', {
    method: 'POST',
    body: formData
})
.then(response => response.json())
.then(data => console.log(data));
```

## 📊 Output Schema

The API returns structured JSON matching this exact schema:

```json
{
  "category": "",
  "length": "",
  "silhouette": "",
  "neckline": "",
  "sleeves_or_straps": "",
  "fabric": "",
  "embellishments": [],
  "back_style": "",
  "occasion": ""
}
```

**Rules:**
- Only visually verifiable attributes are extracted
- No guessing, inference, or assumptions
- Empty strings (`""`) or empty arrays (`[]`) for unclear attributes
- No extra keys beyond the schema
- Valid JSON only (no explanations)

## 🔧 Configuration

### File Size Limit
Default: 16MB per image
Modify in `app.py`:
```python
MAX_FILE_SIZE = 16 * 1024 * 1024  # Change this value
```

### Allowed File Types
Default: PNG, JPG, JPEG, GIF, WEBP
Modify in `app.py`:
```python
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}
```

### Gemini Model
Default: `gemini-2.0-flash-exp`
Modify in `app.py`:
```python
model="gemini-2.0-flash-exp"  # Change model name
```

## 🏗️ Project Structure

```
gen-image/
├── app.py                 # Flask backend application
├── requirements.txt       # Python dependencies
├── README.md             # This file
├── templates/
│   └── index.html        # Frontend web interface
├── static/               # Static files (CSS, JS, images)
└── uploads/              # Temporary upload directory (auto-created)
```

## 🛡️ Production Considerations

For production deployment, consider:

1. **Environment Variables**: Use a `.env` file with `python-dotenv`
2. **WSGI Server**: Use Gunicorn or uWSGI instead of Flask's development server
3. **Reverse Proxy**: Use Nginx as a reverse proxy
4. **HTTPS**: Enable SSL/TLS certificates
5. **Rate Limiting**: Add rate limiting to prevent abuse
6. **Error Logging**: Implement proper logging (e.g., using `logging` module)
7. **Database**: Store results if needed for future reference
8. **Caching**: Implement caching for frequently accessed images
9. **File Cleanup**: Implement automatic cleanup of uploaded files

## 🐛 Troubleshooting

### "GEMINI_API_KEY environment variable is not set"
- Make sure you've set the environment variable correctly
- Restart your terminal/IDE after setting it
- Verify with: `echo $GEMINI_API_KEY` (Linux/Mac) or `echo %GEMINI_API_KEY%` (Windows)

### Port Already in Use
- Change the port in `app.py`: `app.run(port=5001)`
- Or kill the process using port 5000

### Import Errors
- Make sure virtual environment is activated
- Reinstall dependencies: `pip install -r requirements.txt --force-reinstall`

## 📝 License

This project is created for interview/task purposes.

## 👤 Author

Created for Task 2 - Structured Attribute Extraction

## 🙏 Acknowledgments

- Google Gemini AI for image analysis capabilities
- Flask framework for the web backend

