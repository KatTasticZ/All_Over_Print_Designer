# Quick Start Guide - All-Over Print Design Studio

Get your AI-powered all-over print design app running in 5 minutes!

---

## 🚀 Fast Setup (3 Commands)

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Run the demo (optional - see how it works)
python demo.py

# 3. Start the web application
python app.py
```

Then open your browser to: **http://localhost:5000**

---

## 📦 What You Get

Your all-over print design app includes:

### ✅ Core Features
- **AI Image Analysis** - Automatically understands your image content
- **Smart Recommendations** - Suggests best garment types for your design
- **Auto-Mapping** - Perfect sizing and positioning without manual work
- **6 Garment Types** - Hoodie, T-shirt, Sweatpants, Shorts, Tank, Joggers
- **Print-Ready Output** - 300 DPI templates ready for production
- **Realistic Mockups** - Preview how designs look on actual garments

### 📁 Files Included
```
├── app.py                    # Main Flask web application
├── demo.py                   # Demonstration script
├── requirements.txt          # Python dependencies
├── garment_templates.json    # Garment specifications
├── README.md                 # Full documentation
├── QUICK_START.md           # This file
├── templates/
│   └── index.html           # Web interface
└── static/
    ├── css/style.css        # Styling
    └── js/app.js            # Frontend logic
```

---

## 🎯 Usage Examples

### Example 1: Galaxy Pattern on Hoodie
1. Upload a galaxy/space image
2. Click "Analyze Image"
3. Select "Hoodie" (AI will recommend this)
4. Click "Generate Design"
5. Download mockup + print template

**Result**: Full-coverage galaxy design perfectly mapped to hoodie template

### Example 2: Character Design on T-Shirt
1. Upload your Goku/character image
2. AI analyzes and recommends T-Shirt/Hoodie
3. Customize position (centered/top/full)
4. Generate and download

**Result**: Character positioned perfectly on front and back of shirt

### Example 3: Abstract Pattern on Sweatpants
1. Upload abstract/geometric pattern
2. AI suggests Sweatpants/Shorts
3. Adjust scale and saturation
4. Generate print-ready files

**Result**: Seamless pattern across both legs with proper seam avoidance

---

## 🛠️ Installation Details

### Prerequisites
- Python 3.8+ installed
- 4GB RAM (8GB recommended)
- Modern web browser

### Step-by-Step Installation

**1. Install Python Dependencies**
```bash
pip install -r requirements.txt
```

If you encounter errors, try:
```bash
pip install --upgrade pip
pip install -r requirements.txt --no-cache-dir
```

**2. Verify Installation**
```bash
python -c "import flask, PIL, numpy, cv2; print('✓ All dependencies installed')"
```

**3. Create Directories** (automatic, but if needed):
```bash
mkdir -p uploads output templates/garments static/css static/js
```

---

## 🎬 Running the Demo

See the system in action before uploading your own images:

```bash
python demo.py
```

This will:
- Create 3 sample design images (galaxy, character, abstract)
- Analyze each image with AI
- Generate print templates for recommended garments
- Create realistic mockup previews
- Save all files to `demo_output/`

**Demo Output:**
```
demo_output/
├── sample_galaxy.png                    # Sample galaxy pattern
├── sample_character.png                 # Sample character design
├── sample_abstract.png                  # Sample abstract pattern
├── galaxy_hoodie_template.png          # Print-ready template
├── galaxy_hoodie_mockup.png            # Realistic preview
├── galaxy_hoodie_specs.json            # Technical specifications
└── (similar files for other designs)
```

---

## 🌐 Starting the Web App

```bash
python app.py
```

You'll see:
```
 * Running on http://127.0.0.1:5000
 * Running on http://192.168.x.x:5000
```

Open **http://localhost:5000** in your browser.

### Web Interface Steps:
1. **Upload** - Drag & drop your image or click to browse
2. **Analyze** - AI examines your image (5-10 seconds)
3. **Select** - Choose recommended garment or pick your own
4. **Customize** - Adjust position, scale, orientation, colors
5. **Generate** - Create print-ready files (10-15 seconds)
6. **Download** - Get mockup, template, or ZIP with all files

---

## 🔧 Troubleshooting

### Common Issues

**Issue**: `ModuleNotFoundError: No module named 'flask'`
```bash
# Solution:
pip install flask
```

**Issue**: `ModuleNotFoundError: No module named 'cv2'`
```bash
# Solution:
pip install opencv-python
```

**Issue**: Port 5000 already in use
```bash
# Solution: Use different port
python app.py --port 8080
# Or edit app.py and change: app.run(port=8080)
```

**Issue**: Images not uploading
- Check file size (must be < 10MB)
- Verify format (JPG, PNG, GIF only)
- Check browser console for errors

**Issue**: Slow processing
- Reduce image size before uploading
- Close other applications to free memory
- For production, use gunicorn instead of Flask dev server

---

## 📊 API Quick Reference

If you want to integrate with your existing system:

### Analyze Image
```bash
curl -X POST http://localhost:5000/api/analyze \
  -F "image=@mydesign.jpg"
```

### Generate Design
```bash
curl -X POST http://localhost:5000/api/generate \
  -F "image=@mydesign.jpg" \
  -F "garment_type=hoodie" \
  -F "position=center" \
  -F "scale=1.0"
```

Response includes URLs to mockup and template files.

---

## 🚀 Production Deployment

### For Small-Scale Use (10-50 users)

```bash
# Install gunicorn
pip install gunicorn

# Run with 4 worker processes
gunicorn -w 4 -b 0.0.0.0:8000 app:app
```

### For Medium-Scale Use (50-500 users)

Use Nginx as reverse proxy:

```nginx
# /etc/nginx/sites-available/aop-studio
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
        expires 30d;
    }
}
```

```bash
# Enable site and restart Nginx
sudo ln -s /etc/nginx/sites-available/aop-studio /etc/nginx/sites-enabled/
sudo systemctl restart nginx
```

### For Large-Scale Use (500+ users)

Consider:
- **Load Balancing**: Multiple app instances behind load balancer
- **Caching**: Redis for session/result caching
- **Queue System**: Celery for async processing
- **CDN**: Cloudflare/CloudFront for static assets
- **Database**: PostgreSQL for design history and analytics

---

## 💡 Tips & Best Practices

### For Best Results:
1. **Image Quality**: Use high-resolution images (2000x2000+ px)
2. **File Format**: PNG for graphics with transparency, JPG for photos
3. **Content**: Images with clear focal points work best
4. **Colors**: Vibrant colors translate better to print

### Garment Selection Guide:
- **Hoodies**: Best for detailed images, characters, complex designs
- **T-Shirts**: Great for bold graphics, logos, simple designs
- **Sweatpants/Joggers**: Perfect for patterns and textures
- **Shorts**: Ideal for bright, summer-themed patterns
- **Tank Tops**: Best for vertical designs and athletic graphics

### Print Production Tips:
1. Always use the generated templates (300 DPI, proper sizing)
2. Convert to CMYK before sending to printer
3. Communicate bleed specifications to printer
4. Order test prints before bulk production
5. Check garment material compatibility with print method

---

## 🎓 Learning Resources

### Understanding the Code:
- `app.py` - Flask routes and API endpoints
- `static/js/app.js` - Frontend JavaScript logic
- `garment_templates.json` - Template specifications

### Customization:
- Add new garments: Edit `garment_templates.json`
- Change UI colors: Modify `static/css/style.css`
- Adjust AI logic: Edit analysis functions in `app.py`

### Integration:
- REST API for e-commerce platforms
- Webhook support for automation
- Batch processing for multiple designs

---

## 📞 Next Steps

1. ✅ Run the demo: `python demo.py`
2. ✅ Start the app: `python app.py`
3. ✅ Upload your first design
4. ✅ Download print-ready files
5. ✅ Send to printer or print-on-demand service

---

## 🎉 You're Ready!

Your AI-powered all-over print design studio is ready to use.

Start creating professional garment designs in minutes instead of hours!

**Questions or Issues?** Check README.md for detailed documentation.

---

*Happy Designing! 🎨👕*
