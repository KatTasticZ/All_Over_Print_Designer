# All-Over Print Design Studio

## AI-Powered Automatic Garment Design Mapping System

Transform any image into professional all-over print designs for clothing with intelligent AI-powered layout optimization. This application automatically maps uploaded images (like Goku characters, galaxy patterns, or any artwork) onto clothing templates with perfect sizing, positioning, and distortion handling.

---

## 🚀 Features

### Core Capabilities
- **AI Image Analysis**: Automatically analyzes uploaded images to understand content type, composition, and optimal garment matches
- **Intelligent Garment Recommendations**: Machine learning algorithms suggest the best garment types based on image characteristics
- **Automatic Image Mapping**: Smart algorithms handle sizing, rotation, and positioning without manual intervention
- **Multiple Garment Types**: Support for hoodies, t-shirts, sweatpants, shorts, tank tops, and joggers
- **Real-time Preview**: Generate realistic mockups showing how the design will look on the garment
- **Print-Ready Templates**: Export production-ready templates with proper bleed, resolution, and color profiles
- **Customization Options**: Fine-tune position, scale, orientation, and color enhancement
- **Batch Processing**: Process multiple designs efficiently

### Technical Features
- **300 DPI Print Resolution**: Professional-quality output for commercial printing
- **CMYK Color Conversion**: Automatic conversion for print accuracy
- **Perspective Correction**: Intelligent warping for 3D garment surfaces
- **Seam Awareness**: Avoids critical design placement on garment seams
- **Multi-format Export**: PNG, PDF, and ZIP downloads available
- **RESTful API**: Easy integration with existing e-commerce platforms

---

## 📋 Requirements

### System Requirements
- Python 3.8 or higher
- 4GB RAM minimum (8GB recommended)
- 500MB disk space for application
- Modern web browser (Chrome, Firefox, Safari, Edge)

### Python Dependencies
All dependencies are listed in `requirements.txt`:
- Flask 2.3.0+ (Web framework)
- Pillow 10.0.0+ (Image processing)
- NumPy 1.24.0+ (Numerical computations)
- OpenCV-Python 4.8.0+ (Advanced image operations)
- scikit-image 0.21.0+ (Image analysis)
- scikit-learn 1.3.0+ (ML recommendations)

---

## 🛠️ Installation

### 1. Clone or Download
```bash
# If using git
git clone <repository-url>
cd all-over-print-studio

# Or simply extract the downloaded files to a directory
```

### 2. Create Virtual Environment (Recommended)
```bash
# Create virtual environment
python3 -m venv venv

# Activate it
# On macOS/Linux:
source venv/bin/activate
# On Windows:
venv\Scripts\activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Create Required Directories
```bash
mkdir -p uploads output templates/garments static/css static/js
```

### 5. Run the Application
```bash
python app.py
```

The application will start on `http://localhost:5000`

---

## 🎯 Quick Start Guide

### For End Users (Web Interface)

1. **Upload Your Image**
   - Drag and drop your design image or click to browse
   - Supported formats: JPG, PNG, GIF
   - Maximum file size: 10MB

2. **AI Analysis**
   - Click "Analyze Image & Suggest Garments"
   - The AI will analyze your image and recommend suitable garment types
   - Review the recommendations highlighted with badges

3. **Select Garment**
   - Click on your preferred garment type
   - Customize position, scale, orientation, and colors if desired

4. **Generate Design**
   - Click "Generate Print-Ready Design"
   - Wait for processing (typically 5-15 seconds)

5. **Download Results**
   - Preview the realistic mockup
   - Download the print template for production
   - Download all files as a ZIP for convenience

### For Developers (API Integration)

#### Analyze Image
```bash
curl -X POST http://localhost:5000/api/analyze \
  -F "image=@galaxy.jpg"
```

Response:
```json
{
  "success": true,
  "analysis": {
    "image_type": "abstract",
    "dominant_colors": ["#1a1a2e", "#16213e", "#0f3460"],
    "aspect_ratio": "landscape",
    "complexity": "high"
  },
  "recommended_garments": ["hoodie", "sweatpants", "tshirt"]
}
```

#### Generate Design
```bash
curl -X POST http://localhost:5000/api/generate \
  -F "image=@galaxy.jpg" \
  -F "garment_type=hoodie" \
  -F "position=center" \
  -F "scale=1.0"
```

Response:
```json
{
  "success": true,
  "session_id": "abc123",
  "mockup_url": "/output/abc123/mockup.png",
  "template_url": "/output/abc123/template.png",
  "specifications": {
    "resolution": "300 DPI",
    "color_mode": "CMYK",
    "template_size": "4800x6000",
    "file_format": "PNG"
  }
}
```

---

## 🏗️ Architecture

### Directory Structure
```
all-over-print-studio/
├── app.py                      # Main Flask application
├── requirements.txt            # Python dependencies
├── README.md                   # This file
├── static/
│   ├── css/
│   │   └── style.css          # UI styling
│   └── js/
│       └── app.js             # Frontend logic
├── templates/
│   ├── index.html             # Main web interface
│   └── garments/              # Garment template files
│       ├── hoodie_template.png
│       ├── tshirt_template.png
│       └── ...
├── uploads/                    # Temporary image uploads
└── output/                     # Generated designs
    └── [session_id]/
        ├── mockup.png         # Realistic preview
        ├── template.png       # Print-ready template
        └── specifications.json
```

### Technology Stack

**Backend:**
- **Flask**: Lightweight web framework for API and routing
- **Pillow**: Core image manipulation and processing
- **NumPy**: Fast array operations for image data
- **OpenCV**: Advanced transformations and perspective correction
- **scikit-image**: Image analysis and feature detection
- **scikit-learn**: ML-based garment recommendations

**Frontend:**
- **HTML5**: Semantic markup
- **CSS3**: Modern styling with gradients and animations
- **Vanilla JavaScript**: No dependencies, lightweight and fast
- **Fetch API**: Asynchronous communication with backend

---

## 🎨 How It Works

### 1. Image Analysis Pipeline
```
Upload Image → Color Analysis → Content Detection → 
Composition Analysis → Feature Extraction → 
Garment Recommendation Algorithm
```

**Analysis Features:**
- **Content Type Detection**: Identifies characters, landscapes, patterns, abstract art
- **Color Extraction**: Finds dominant colors and analyzes palette
- **Aspect Ratio Analysis**: Determines if image is portrait, landscape, or square
- **Complexity Scoring**: Evaluates detail density for optimal garment selection

### 2. Garment Mapping Algorithm
```
Load Template → Calculate Mapping Points → 
Apply Perspective Transform → Smart Positioning → 
Scale Optimization → Color Correction → 
Final Compositing
```

**Mapping Features:**
- **Perspective Warping**: Intelligent 3D-to-2D transformation for realistic draping
- **Seam Avoidance**: Keeps critical design elements away from garment seams
- **Aspect Preservation**: Maintains original image proportions without distortion
- **Smart Scaling**: Automatically calculates optimal size for full coverage

### 3. Print Template Generation
```
Original Design → Resolution Upscaling → 
CMYK Conversion → Bleed Addition → 
Cut Marks → Color Profile Embedding → 
Export at 300 DPI
```

---

## 📐 Garment Templates

### Template Specifications

Each garment template includes:
- **Mapping Points**: Coordinates for precise image placement
- **Bleed Areas**: Extra space for printing margins
- **Seam Locations**: Areas to avoid for critical design elements
- **Print Zones**: Areas where design should be applied

### Available Garments

| Garment | Template Size | Print Area | Best For |
|---------|---------------|------------|----------|
| Hoodie | 4800×6000 px | Front, Back, Sleeves | Detailed images, characters |
| T-Shirt | 4000×5000 px | Front, Back | Bold graphics, logos |
| Sweatpants | 3600×7200 px | Full legs | Patterns, textures |
| Shorts | 3600×4000 px | Full coverage | Bright patterns |
| Tank Top | 3200×4500 px | Front, Back | Vertical designs |
| Joggers | 3600×7000 px | Athletic fit | Active wear patterns |

### Custom Templates

To add your own garment template:

1. Create a high-resolution template image (minimum 300 DPI)
2. Define mapping points in JSON format:
```json
{
  "garment_type": "custom_hoodie",
  "dimensions": {
    "width": 4800,
    "height": 6000
  },
  "mapping_points": {
    "front": {
      "top_left": [400, 800],
      "top_right": [2400, 800],
      "bottom_left": [400, 3200],
      "bottom_right": [2400, 3200]
    }
  },
  "seam_zones": [
    {"x": 1400, "y": 0, "width": 100, "height": 6000}
  ]
}
```
3. Save template and JSON to `templates/garments/`
4. Restart the application

---

## ⚙️ Configuration

### Application Settings

Edit `app.py` to customize:

```python
# File upload settings
app.config['MAX_CONTENT_LENGTH'] = 10 * 1024 * 1024  # 10MB max
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['OUTPUT_FOLDER'] = 'output'

# Image processing settings
PRINT_DPI = 300
COLOR_MODE = 'CMYK'
OUTPUT_FORMAT = 'PNG'

# AI recommendation settings
RECOMMENDATION_THRESHOLD = 0.7
MAX_RECOMMENDATIONS = 3
```

### Production Deployment

For production environments:

1. **Use a Production Server**
```bash
# Install gunicorn
pip install gunicorn

# Run with gunicorn
gunicorn -w 4 -b 0.0.0.0:8000 app:app
```

2. **Configure Nginx (Reverse Proxy)**
```nginx
server {
    listen 80;
    server_name yourdomain.com;

    client_max_body_size 10M;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }

    location /static {
        alias /path/to/app/static;
    }
}
```

3. **Enable HTTPS**
```bash
# Using Let's Encrypt
sudo certbot --nginx -d yourdomain.com
```

---

## 🔧 API Reference

### Endpoints

#### POST `/api/analyze`
Analyzes uploaded image and provides garment recommendations.

**Parameters:**
- `image` (file, required): Image file to analyze

**Response:**
```json
{
  "success": true,
  "analysis": {
    "image_type": "character",
    "dominant_colors": ["#ff0000", "#0000ff"],
    "aspect_ratio": "portrait",
    "complexity": "high"
  },
  "recommended_garments": ["hoodie", "tshirt"]
}
```

#### POST `/api/generate`
Generates print-ready design for selected garment.

**Parameters:**
- `image` (file, required): Design image
- `garment_type` (string, required): Type of garment
- `position` (string, optional): Design position (center, top, bottom, full)
- `scale` (float, optional): Scale factor (0.5-2.0, default: 1.0)
- `rotation` (int, optional): Rotation in degrees (0, 90, 180, 270)
- `saturation` (float, optional): Color saturation (0.5-1.5, default: 1.0)

**Response:**
```json
{
  "success": true,
  "session_id": "unique-id",
  "mockup_url": "/output/unique-id/mockup.png",
  "template_url": "/output/unique-id/template.png",
  "specifications": {
    "resolution": "300 DPI",
    "color_mode": "CMYK",
    "template_size": "4800x6000",
    "file_format": "PNG"
  }
}
```

#### POST `/api/download-all`
Downloads all files for a session as ZIP.

**Parameters:**
- `session_id` (string, required): Session identifier

**Response:**
Binary ZIP file

---

## 🐛 Troubleshooting

### Common Issues

**Issue: "Module not found" errors**
```bash
# Solution: Reinstall dependencies
pip install -r requirements.txt --force-reinstall
```

**Issue: Low-quality output images**
```python
# Solution: Check DPI settings in app.py
PRINT_DPI = 300  # Ensure this is set correctly
```

**Issue: Image mapping looks distorted**
```python
# Solution: Verify garment template mapping points
# Check templates/garments/[garment]_mapping.json
```

**Issue: Slow processing times**
```python
# Solution: Optimize image size before processing
# Or increase server resources
```

**Issue: File upload fails**
```python
# Solution: Check max upload size
app.config['MAX_CONTENT_LENGTH'] = 20 * 1024 * 1024  # Increase to 20MB
```

---

## 🚀 Performance Optimization

### For Large-Scale Deployments

1. **Add Redis Caching**
```python
from flask_caching import Cache
cache = Cache(app, config={'CACHE_TYPE': 'redis'})
```

2. **Use Celery for Async Processing**
```python
from celery import Celery
celery = Celery(app.name, broker='redis://localhost:6379/0')
```

3. **Enable CDN for Static Assets**
- Host static files on CDN
- Update static file URLs in templates

4. **Database Integration**
- Store design history
- Track user sessions
- Analytics and reporting

---

## 📝 License

This project is provided as-is for educational and commercial use.

---

## 🤝 Support

For questions, issues, or feature requests:
- Check the documentation above
- Review common troubleshooting steps
- Examine the code comments for implementation details

---

## 🎉 Credits

Built with advanced AI image processing algorithms and modern web technologies.

**Technologies:**
- Flask Web Framework
- Pillow Image Library
- OpenCV Computer Vision
- NumPy Scientific Computing
- scikit-image & scikit-learn Machine Learning

---

## 📅 Version History

**v1.0.0** - Initial Release
- Core image mapping functionality
- 6 garment types supported
- AI-powered recommendations
- Web interface and REST API
- Print-ready template generation

---

*Ready to transform your designs into professional all-over print garments!* 🎨👕
