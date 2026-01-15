from flask import Flask, request, jsonify, send_from_directory, render_template
from flask_cors import CORS
from google import genai
from google.genai import types
import os
import json
import re
from werkzeug.utils import secure_filename
from typing import List, Dict, Any
import mimetypes

app = Flask(__name__, static_folder='static', template_folder='templates')
CORS(app)

# Configuration
UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}
MAX_FILE_SIZE = 16 * 1024 * 1024  # 16MB max file size

# Create uploads directory if it doesn't exist
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Initialize Gemini client
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")
if not GEMINI_API_KEY:
    raise ValueError("GEMINI_API_KEY environment variable is not set")

client = genai.Client(api_key=GEMINI_API_KEY)

# Strict production prompt (verbatim)
PROMPT = """You are a visual attribute extraction system for fashion e-commerce.

Your task is to analyze the provided garment image and extract ONLY attributes that are directly, clearly, and objectively visible in the image.

STRICT OUTPUT RULES:
- Return VALID JSON only.
- The output MUST match the schema EXACTLY.
- Do NOT include explanations, comments, markdown, or extra keys.
- Do NOT guess, infer, or assume any information.
- If an attribute is not clearly and confidently visible, return an empty string "" or an empty array [].
- Do NOT use placeholder values such as "Unknown", "N/A", or "Not visible".

DATA SOURCE CONSTRAINT:
- Use visual evidence present in the image only.
- Do NOT rely on product knowledge, cultural context, or typical usage.

CATEGORY RULES:
- category MUST be one of the following values only:
  ["Dress", "Maxi Dress", "Gown", "Kurta", "Anarkali"]
- Select a category ONLY if the garment type is visually obvious and unambiguous.
- If multiple categories could reasonably apply, return an empty string.

ATTRIBUTE-SPECIFIC RULES:

- length:
  - Populate only if the garment’s vertical extent is clearly visible.
  - Examples: "Mini", "Knee-length", "Midi", "Maxi"

- silhouette:
  - Describe ONLY the visible shape of the garment’s lower body.
  - Allowed values only: ["Straight", "Flared", "Fitted"]
  - Do NOT use cultural, traditional, or style-based silhouette names.

- neckline:
  - Populate only if the neckline shape is clearly visible from the front.
  - Examples: "V-neck", "Round neck", "Square neck"

- sleeves_or_straps:
  - Populate only if sleeve or strap length/type is clearly visible.
  - Examples: "Sleeveless", "Short sleeves", "Long sleeves", "Spaghetti straps"

- fabric:
  - Leave empty unless the material is visually undeniable (e.g., denim, leather).
  - Do NOT guess fabric type or composition.

- embellishments:
  - Populate ONLY if surface decoration is clearly visible on the garment.
  - Allowed examples: ["Embroidery", "Printed motifs", "Sequins"]
  - Do NOT infer craftsmanship or technique.

- back_style:
  - Populate ONLY if the back of the garment is clearly visible.
  - Otherwise, return an empty string.

- occasion:
  - Leave empty unless explicitly indicated by visible text, symbols, or universally recognized costume markings.
  - Do NOT infer usage or context.

FORBIDDEN:
- Brand names
- Designer references
- Trends
- Seasons
- Cultural or stylistic inference
- Fabric composition guesses
- Assumptions based on typical fashion usage

OUTPUT SCHEMA (must be followed exactly):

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
}"""


def allowed_file(filename: str) -> bool:
    """Check if file extension is allowed"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def get_mime_type(filename: str) -> str:
    """Get MIME type for image file"""
    mime_type, _ = mimetypes.guess_type(filename)
    if mime_type:
        return mime_type
    ext = filename.rsplit('.', 1)[1].lower()
    mime_map = {
        'jpg': 'image/jpeg',
        'jpeg': 'image/jpeg',
        'png': 'image/png',
        'gif': 'image/gif',
        'webp': 'image/webp'
    }
    return mime_map.get(ext, 'image/jpeg')


def extract_json_from_response(text: str) -> Dict[str, Any]:
    """Extract JSON from Gemini response, handling markdown code blocks"""
    # Remove markdown code blocks if present
    text = re.sub(r'```json\s*', '', text)
    text = re.sub(r'```\s*', '', text)
    text = text.strip()
    
    # Try to find JSON object
    json_match = re.search(r'\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\}', text, re.DOTALL)
    if json_match:
        try:
            return json.loads(json_match.group(0))
        except json.JSONDecodeError:
            pass
    
    # Fallback: try parsing the entire text
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        # Return empty schema if parsing fails
        return {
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


def validate_schema(data: Dict[str, Any]) -> Dict[str, Any]:
    """Validate and enforce schema structure"""
    schema = {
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
    
    # Only include keys from schema
    validated = {}
    for key in schema.keys():
        if key in data:
            if key == "embellishments" and isinstance(data[key], list):
                validated[key] = data[key]
            elif isinstance(data[key], str):
                validated[key] = data[key]
            else:
                validated[key] = schema[key]
        else:
            validated[key] = schema[key]
    
    return validated


def process_image(image_bytes: bytes, mime_type: str) -> Dict[str, Any]:
    """Process a single image and extract attributes"""
    try:
        response = client.models.generate_content(
            model="gemini-3-flash-preview",
            contents=[
                types.Part.from_bytes(
                    data=image_bytes,
                    mime_type=mime_type,
                ),
                PROMPT,
            ],
        )
        
        # Extract and validate JSON
        extracted_data = extract_json_from_response(response.text)
        validated_data = validate_schema(extracted_data)
        
        return {
            "success": True,
            "data": validated_data
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "data": {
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
        }


@app.route('/')
def index():
    """Serve the frontend"""
    return render_template('index.html')


@app.route('/api/extract', methods=['POST'])
def extract_attributes():
    """API endpoint for single image extraction"""
    try:
        # Check if file is present
        if 'image' not in request.files:
            return jsonify({
                "success": False,
                "error": "No image file provided"
            }), 400
        
        file = request.files['image']
        
        if file.filename == '':
            return jsonify({
                "success": False,
                "error": "No file selected"
            }), 400
        
        if not allowed_file(file.filename):
            return jsonify({
                "success": False,
                "error": f"Invalid file type. Allowed types: {', '.join(ALLOWED_EXTENSIONS)}"
            }), 400
        
        # Read image bytes
        image_bytes = file.read()
        
        if len(image_bytes) > MAX_FILE_SIZE:
            return jsonify({
                "success": False,
                "error": f"File size exceeds maximum allowed size of {MAX_FILE_SIZE / (1024*1024)}MB"
            }), 400
        
        # Get MIME type
        mime_type = get_mime_type(file.filename)
        
        # Process image
        result = process_image(image_bytes, mime_type)
        
        if result["success"]:
            return jsonify(result), 200
        else:
            return jsonify(result), 500
            
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@app.route('/api/extract-batch', methods=['POST'])
def extract_attributes_batch():
    """API endpoint for multiple image extraction"""
    try:
        # Check if files are present
        if 'images' not in request.files:
            return jsonify({
                "success": False,
                "error": "No image files provided"
            }), 400
        
        files = request.files.getlist('images')
        
        if not files or all(f.filename == '' for f in files):
            return jsonify({
                "success": False,
                "error": "No files selected"
            }), 400
        
        results = []
        
        for file in files:
            if file.filename == '':
                continue
            
            if not allowed_file(file.filename):
                results.append({
                    "filename": file.filename,
                    "success": False,
                    "error": f"Invalid file type",
                    "data": None
                })
                continue
            
            try:
                # Read image bytes
                image_bytes = file.read()
                
                if len(image_bytes) > MAX_FILE_SIZE:
                    results.append({
                        "filename": file.filename,
                        "success": False,
                        "error": f"File size exceeds maximum allowed size",
                        "data": None
                    })
                    continue
                
                # Get MIME type
                mime_type = get_mime_type(file.filename)
                
                # Process image
                result = process_image(image_bytes, mime_type)
                
                results.append({
                    "filename": file.filename,
                    "success": result["success"],
                    "error": result.get("error"),
                    "data": result.get("data")
                })
                
            except Exception as e:
                results.append({
                    "filename": file.filename,
                    "success": False,
                    "error": str(e),
                    "data": None
                })
        
        return jsonify({
            "success": True,
            "results": results,
            "total": len(results),
            "successful": sum(1 for r in results if r["success"])
        }), 200
        
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "service": "Fashion Attribute Extraction API"
    }), 200


if __name__ == '__main__':
    # Get port from environment variable (Render sets this automatically)
    port = int(os.environ.get('PORT', 5000))
    # Disable debug mode in production
    debug = os.environ.get('FLASK_ENV') == 'development'
    app.run(debug=debug, host='0.0.0.0', port=port)
