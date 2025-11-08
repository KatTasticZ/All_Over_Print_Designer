#!/usr/bin/env python3
"""
All-Over Print Design Automation System
AI-powered app that automatically maps user-uploaded images onto clothing templates
with perfect sizing, positioning, and distortion for print-ready designs.
"""

from flask import Flask, request, jsonify, render_template, send_file
from werkzeug.utils import secure_filename
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
import json
import os
from datetime import datetime
import uuid
import logging
from typing import Dict, List, Tuple, Optional
import math

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['OUTPUT_FOLDER'] = 'outputs'
app.config['TEMPLATES_FOLDER'] = 'garment_templates'

# Create necessary directories
for folder in [app.config['UPLOAD_FOLDER'], app.config['OUTPUT_FOLDER'], app.config['TEMPLATES_FOLDER']]:
    os.makedirs(folder, exist_ok=True)

class GarmentTemplate:
    """Represents a garment template with mapping zones and print areas"""
    
    def __init__(self, name: str, template_path: str, mapping_zones: Dict):
        self.name = name
        self.template_path = template_path
        self.mapping_zones = mapping_zones
        self.template_image = None
        self.load_template()
    
    def load_template(self):
        """Load the garment template image"""
        try:
            self.template_image = cv2.imread(self.template_path)
            if self.template_image is None:
                logger.error(f"Failed to load template: {self.template_path}")
        except Exception as e:
            logger.error(f"Error loading template {self.name}: {e}")

class AllOverPrintEngine:
    """Core engine for AI-powered all-over print design automation"""
    
    def __init__(self):
        self.garment_templates = self._load_garment_templates()
        self.supported_formats = ['jpg', 'jpeg', 'png', 'bmp', 'tiff']
    
    def _load_garment_templates(self) -> Dict[str, GarmentTemplate]:
        """Load all available garment templates with their mapping zones"""
        templates = {}
        
        # Define garment templates with their print zones
        template_configs = {
            'hoodie_front': {
                'mapping_zones': {
                    'main_body': {'x': 0.2, 'y': 0.3, 'width': 0.6, 'height': 0.5},
                    'sleeves': [
                        {'x': 0.05, 'y': 0.25, 'width': 0.15, 'height': 0.6},
                        {'x': 0.8, 'y': 0.25, 'width': 0.15, 'height': 0.6}
                    ],
                    'hood': {'x': 0.3, 'y': 0.05, 'width': 0.4, 'height': 0.25}
                },
                'distortion_type': 'perspective',
                'seam_areas': [
                    {'x': 0.19, 'y': 0.25, 'width': 0.02, 'height': 0.6},  # Left seam
                    {'x': 0.79, 'y': 0.25, 'width': 0.02, 'height': 0.6}   # Right seam
                ]
            },
            'hoodie_back': {
                'mapping_zones': {
                    'main_body': {'x': 0.2, 'y': 0.3, 'width': 0.6, 'height': 0.6},
                    'sleeves': [
                        {'x': 0.05, 'y': 0.25, 'width': 0.15, 'height': 0.6},
                        {'x': 0.8, 'y': 0.25, 'width': 0.15, 'height': 0.6}
                    ]
                },
                'distortion_type': 'cylindrical'
            },
            't_shirt_front': {
                'mapping_zones': {
                    'main_body': {'x': 0.25, 'y': 0.25, 'width': 0.5, 'height': 0.6},
                    'sleeves': [
                        {'x': 0.05, 'y': 0.2, 'width': 0.2, 'height': 0.4},
                        {'x': 0.75, 'y': 0.2, 'width': 0.2, 'height': 0.4}
                    ]
                },
                'distortion_type': 'minimal'
            },
            'tank_top': {
                'mapping_zones': {
                    'main_body': {'x': 0.3, 'y': 0.2, 'width': 0.4, 'height': 0.7}
                },
                'distortion_type': 'stretch'
            }
        }
        
        # Create template objects
        for template_name, config in template_configs.items():
            template_path = os.path.join(app.config['TEMPLATES_FOLDER'], f'{template_name}.png')
            templates[template_name] = GarmentTemplate(template_name, template_path, config)
        
        return templates
    
    def analyze_uploaded_image(self, image_path: str) -> Dict:
        """Analyze uploaded image to determine optimal mapping strategy"""
        try:
            # Load image
            img = cv2.imread(image_path)
            if img is None:
                raise ValueError("Could not load image")
            
            # Convert to RGB for analysis
            img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
            height, width = img.shape[:2]
            
            # Analyze image properties
            analysis = {
                'dimensions': {'width': width, 'height': height},
                'aspect_ratio': width / height,
                'file_size': os.path.getsize(image_path),
                'dominant_colors': self._extract_dominant_colors(img_rgb),
                'image_type': self._classify_image_type(img_rgb),
                'complexity': self._calculate_complexity(img_rgb),
                'edge_density': self._calculate_edge_density(img),
                'symmetry_score': self._calculate_symmetry(img_rgb)
            }
            
            # Determine optimal garment recommendations
            analysis['recommended_garments'] = self._recommend_garments(analysis)
            
            return analysis
            
        except Exception as e:
            logger.error(f"Error analyzing image: {e}")
            return {'error': str(e)}
    
    def _extract_dominant_colors(self, img_rgb: np.ndarray) -> List[List[int]]:
        """Extract dominant colors from image using K-means clustering"""
        try:
            # Reshape image to be a list of pixels
            pixels = img_rgb.reshape(-1, 3)
            
            # Use K-means to find dominant colors
            from sklearn.cluster import KMeans
            kmeans = KMeans(n_clusters=5, random_state=42, n_init=10)
            kmeans.fit(pixels)
            
            # Get dominant colors
            colors = kmeans.cluster_centers_.astype(int)
            return colors.tolist()
            
        except ImportError:
            # Fallback method without sklearn
            return self._extract_colors_simple(img_rgb)
    
    def _extract_colors_simple(self, img_rgb: np.ndarray) -> List[List[int]]:
        """Simple color extraction without sklearn"""
        # Sample colors from different regions
        h, w = img_rgb.shape[:2]
        colors = []
        
        for y in range(0, h, h//3):
            for x in range(0, w, w//3):
                if y < h and x < w:
                    color = img_rgb[y, x].tolist()
                    colors.append(color)
        
        return colors[:5]
    
    def _classify_image_type(self, img_rgb: np.ndarray) -> str:
        """Classify the type of image (character, pattern, abstract, etc.)"""
        # Simple heuristic-based classification
        h, w = img_rgb.shape[:2]
        
        # Calculate color variance
        color_variance = np.var(img_rgb)
        
        # Calculate edge density
        gray = cv2.cvtColor(img_rgb, cv2.COLOR_RGB2GRAY)
        edges = cv2.Canny(gray, 50, 150)
        edge_ratio = np.sum(edges > 0) / (h * w)
        
        # Classification logic
        if edge_ratio > 0.1 and color_variance > 1000:
            return 'character'  # High detail, likely a character or detailed illustration
        elif edge_ratio < 0.05:
            return 'gradient'   # Low edges, likely gradient or simple pattern
        elif color_variance < 500:
            return 'simple'     # Low variance, simple design
        else:
            return 'pattern'    # Medium complexity pattern
    
    def _calculate_complexity(self, img_rgb: np.ndarray) -> float:
        """Calculate image complexity score (0-1)"""
        # Convert to grayscale
        gray = cv2.cvtColor(img_rgb, cv2.COLOR_RGB2GRAY)
        
        # Calculate entropy as complexity measure
        hist = cv2.calcHist([gray], [0], None, [256], [0, 256])
        hist = hist.flatten()
        hist = hist / hist.sum()  # Normalize
        
        # Calculate entropy
        entropy = -np.sum(hist * np.log2(hist + 1e-7))
        
        # Normalize to 0-1 range
        return min(entropy / 8.0, 1.0)
    
    def _calculate_edge_density(self, img: np.ndarray) -> float:
        """Calculate edge density in the image"""
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        edges = cv2.Canny(gray, 50, 150)
        return np.sum(edges > 0) / (img.shape[0] * img.shape[1])
    
    def _calculate_symmetry(self, img_rgb: np.ndarray) -> float:
        """Calculate symmetry score of the image"""
        # Convert to grayscale
        gray = cv2.cvtColor(img_rgb, cv2.COLOR_RGB2GRAY)
        
        # Check horizontal symmetry
        left_half = gray[:, :gray.shape[1]//2]
        right_half = gray[:, gray.shape[1]//2:]
        right_half_flipped = np.fliplr(right_half)
        
        # Resize to match if needed
        min_width = min(left_half.shape[1], right_half_flipped.shape[1])
        left_half = left_half[:, :min_width]
        right_half_flipped = right_half_flipped[:, :min_width]
        
        # Calculate similarity
        if left_half.shape == right_half_flipped.shape:
            diff = np.abs(left_half.astype(float) - right_half_flipped.astype(float))
            symmetry = 1.0 - (np.mean(diff) / 255.0)
            return max(0, symmetry)
        
        return 0.0
    
    def _recommend_garments(self, analysis: Dict) -> List[str]:
        """Recommend optimal garments based on image analysis"""
        recommendations = []
        
        aspect_ratio = analysis['aspect_ratio']
        image_type = analysis['image_type']
        complexity = analysis['complexity']
        
        # Recommendation logic
        if image_type == 'character':
            if aspect_ratio > 1.2:  # Wide character
                recommendations.extend(['hoodie_front', 't_shirt_front'])
            else:  # Tall character
                recommendations.extend(['hoodie_front', 'hoodie_back', 't_shirt_front'])
        
        elif image_type == 'pattern':
            recommendations.extend(['hoodie_front', 'hoodie_back', 't_shirt_front', 'tank_top'])
        
        elif image_type == 'gradient':
            recommendations.extend(['tank_top', 't_shirt_front'])
        
        else:  # Simple or unknown
            recommendations.extend(['t_shirt_front', 'hoodie_front'])
        
        return recommendations[:3]  # Return top 3 recommendations
    
    def generate_all_over_print(self, image_path: str, garment_type: str, 
                               options: Dict = None) -> Dict:
        """Generate all-over print design for specified garment"""
        try:
            if garment_type not in self.garment_templates:
                raise ValueError(f"Unsupported garment type: {garment_type}")
            
            # Load and analyze input image
            analysis = self.analyze_uploaded_image(image_path)
            if 'error' in analysis:
                return analysis
            
            # Get garment template
            template = self.garment_templates[garment_type]
            
            # Generate the mapped design
            result = self._map_image_to_garment(image_path, template, analysis, options)
            
            return result
            
        except Exception as e:
            logger.error(f"Error generating all-over print: {e}")
            return {'error': str(e)}
    
    def _map_image_to_garment(self, image_path: str, template: GarmentTemplate, 
                             analysis: Dict, options: Dict = None) -> Dict:
        """Map the uploaded image to the garment template with AI optimization"""
        try:
            # Load input image
            input_img = cv2.imread(image_path)
            if input_img is None:
                raise ValueError("Could not load input image")
            
            input_pil = Image.fromarray(cv2.cvtColor(input_img, cv2.COLOR_BGR2RGB))
            
            # Create base canvas for the design
            canvas_size = options.get('canvas_size', (2400, 3000)) if options else (2400, 3000)
            design_canvas = Image.new('RGB', canvas_size, (255, 255, 255))
            
            # Process each mapping zone
            mapping_zones = template.mapping_zones['mapping_zones']
            
            # Map to main body
            if 'main_body' in mapping_zones:
                main_zone = mapping_zones['main_body']
                mapped_main = self._map_to_zone(input_pil, main_zone, canvas_size, 
                                              analysis, 'main_body')
                design_canvas.paste(mapped_main, (0, 0), mapped_main if mapped_main.mode == 'RGBA' else None)
            
            # Map to sleeves
            if 'sleeves' in mapping_zones:
                for i, sleeve_zone in enumerate(mapping_zones['sleeves']):
                    mapped_sleeve = self._map_to_zone(input_pil, sleeve_zone, canvas_size, 
                                                    analysis, f'sleeve_{i}')
                    design_canvas.paste(mapped_sleeve, (0, 0), mapped_sleeve if mapped_sleeve.mode == 'RGBA' else None)
            
            # Map to hood (if exists)
            if 'hood' in mapping_zones:
                hood_zone = mapping_zones['hood']
                mapped_hood = self._map_to_zone(input_pil, hood_zone, canvas_size, 
                                              analysis, 'hood')
                design_canvas.paste(mapped_hood, (0, 0), mapped_hood if mapped_hood.mode == 'RGBA' else None)
            
            # Save the result
            output_filename = f"aop_design_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:8]}.png"
            output_path = os.path.join(app.config['OUTPUT_FOLDER'], output_filename)
            design_canvas.save(output_path, 'PNG', quality=95)
            
            # Generate print-ready files
            print_files = self._generate_print_files(design_canvas, template.name, output_filename)
            
            return {
                'success': True,
                'output_path': output_path,
                'output_filename': output_filename,
                'canvas_size': canvas_size,
                'print_files': print_files,
                'garment_type': template.name,
                'processing_time': datetime.now().isoformat(),
                'analysis': analysis
            }
            
        except Exception as e:
            logger.error(f"Error mapping image to garment: {e}")
            return {'error': str(e)}
    
    def _map_to_zone(self, input_img: Image.Image, zone: Dict, canvas_size: Tuple[int, int], 
                     analysis: Dict, zone_type: str) -> Image.Image:
        """Map input image to a specific garment zone with optimal transformation"""
        try:
            canvas_w, canvas_h = canvas_size
            
            # Calculate zone dimensions
            zone_x = int(zone['x'] * canvas_w)
            zone_y = int(zone['y'] * canvas_h)
            zone_w = int(zone['width'] * canvas_w)
            zone_h = int(zone['height'] * canvas_h)
            
            # Create transparent overlay for this zone
            zone_overlay = Image.new('RGBA', canvas_size, (0, 0, 0, 0))
            
            # Determine optimal transformation based on zone type and image analysis
            if zone_type == 'main_body':
                # Main body gets the full image with perspective correction
                transformed = self._apply_perspective_mapping(input_img, (zone_w, zone_h), analysis)
            elif 'sleeve' in zone_type:
                # Sleeves get cropped and stretched version
                transformed = self._apply_sleeve_mapping(input_img, (zone_w, zone_h), analysis)
            elif zone_type == 'hood':
                # Hood gets the top portion of the image
                transformed = self._apply_hood_mapping(input_img, (zone_w, zone_h), analysis)
            else:
                # Default: simple resize
                transformed = input_img.resize((zone_w, zone_h), Image.Resampling.LANCZOS)
            
            # Apply zone-specific adjustments
            transformed = self._apply_zone_adjustments(transformed, zone_type, analysis)
            
            # Paste to zone overlay
            zone_overlay.paste(transformed, (zone_x, zone_y))
            
            return zone_overlay
            
        except Exception as e:
            logger.error(f"Error mapping to zone {zone_type}: {e}")
            # Return empty transparent image as fallback
            return Image.new('RGBA', canvas_size, (0, 0, 0, 0))
    
    def _apply_perspective_mapping(self, img: Image.Image, target_size: Tuple[int, int], 
                                 analysis: Dict) -> Image.Image:
        """Apply perspective transformation for main body mapping"""
        # Resize to target size with aspect ratio preservation
        img_resized = self._resize_with_aspect_ratio(img, target_size)
        
        # Apply subtle perspective effect based on image type
        if analysis['image_type'] == 'character':
            # Characters benefit from slight 3D perspective
            img_resized = self._apply_subtle_perspective(img_resized)
        
        return img_resized
    
    def _apply_sleeve_mapping(self, img: Image.Image, target_size: Tuple[int, int], 
                            analysis: Dict) -> Image.Image:
        """Apply sleeve-specific mapping transformation"""
        # For sleeves, we want to crop and stretch appropriately
        img_w, img_h = img.size
        target_w, target_h = target_size
        
        # Crop to a vertical strip from the side of the image
        crop_width = img_w // 3
        crop_left = img_w // 3  # Take from the left-center area
        
        cropped = img.crop((crop_left, 0, crop_left + crop_width, img_h))
        
        # Resize to sleeve dimensions
        sleeve_img = cropped.resize(target_size, Image.Resampling.LANCZOS)
        
        # Apply subtle distortion for cylindrical effect
        sleeve_img = self._apply_cylindrical_distortion(sleeve_img, intensity=0.1)
        
        return sleeve_img
    
    def _apply_hood_mapping(self, img: Image.Image, target_size: Tuple[int, int], 
                          analysis: Dict) -> Image.Image:
        """Apply hood-specific mapping transformation"""
        img_w, img_h = img.size
        
        # Crop the top portion of the image for the hood
        crop_height = img_h // 2
        cropped = img.crop((0, 0, img_w, crop_height))
        
        # Resize to hood dimensions
        hood_img = cropped.resize(target_size, Image.Resampling.LANCZOS)
        
        # Apply subtle curvature for hood shape
        hood_img = self._apply_hood_curvature(hood_img)
        
        return hood_img
    
    def _resize_with_aspect_ratio(self, img: Image.Image, target_size: Tuple[int, int]) -> Image.Image:
        """Resize image while preserving aspect ratio"""
        img_w, img_h = img.size
        target_w, target_h = target_size
        
        # Calculate scaling factors
        scale_w = target_w / img_w
        scale_h = target_h / img_h
        
        # Use the smaller scale to fit within target
        scale = min(scale_w, scale_h)
        
        new_w = int(img_w * scale)
        new_h = int(img_h * scale)
        
        # Resize image
        resized = img.resize((new_w, new_h), Image.Resampling.LANCZOS)
        
        # Create canvas and center the image
        canvas = Image.new('RGBA', target_size, (0, 0, 0, 0))
        paste_x = (target_w - new_w) // 2
        paste_y = (target_h - new_h) // 2
        canvas.paste(resized, (paste_x, paste_y))
        
        return canvas
    
    def _apply_subtle_perspective(self, img: Image.Image) -> Image.Image:
        """Apply subtle perspective transformation"""
        # Simple perspective effect - slight trapezoid
        width, height = img.size
        
        # Define perspective points (slight inward taper at bottom)
        offset = width * 0.05  # 5% inward taper
        
        # Original corners
        original_points = [(0, 0), (width, 0), (width, height), (0, height)]
        
        # Perspective corners (slightly narrower at bottom)
        perspective_points = [
            (0, 0), 
            (width, 0), 
            (width - offset, height), 
            (offset, height)
        ]
        
        # Apply transformation using PIL's transform
        return img.transform(
            img.size,
            Image.Transform.QUAD,
            data=[point for point in perspective_points for point in (point[0], point[1])],
            resample=Image.Resampling.BILINEAR
        )
    
    def _apply_cylindrical_distortion(self, img: Image.Image, intensity: float = 0.1) -> Image.Image:
        """Apply cylindrical distortion for sleeve wrapping effect"""
        # Convert to numpy array
        img_array = np.array(img)
        height, width = img_array.shape[:2]
        
        # Create coordinate matrices
        x, y = np.meshgrid(np.arange(width), np.arange(height))
        
        # Apply cylindrical mapping
        # Normalize coordinates to [-1, 1]
        x_norm = (x - width/2) / (width/2)
        
        # Apply cylindrical distortion
        x_distorted = x_norm * (1 + intensity * x_norm**2)
        
        # Convert back to pixel coordinates
        x_new = (x_distorted * width/2 + width/2).astype(np.float32)
        y_new = y.astype(np.float32)
        
        # Apply the distortion
        distorted = cv2.remap(img_array, x_new, y_new, cv2.INTER_LINEAR)
        
        return Image.fromarray(distorted)
    
    def _apply_hood_curvature(self, img: Image.Image) -> Image.Image:
        """Apply subtle curvature for hood shape"""
        # Convert to numpy array
        img_array = np.array(img)
        height, width = img_array.shape[:2]
        
        # Create coordinate matrices
        x, y = np.meshgrid(np.arange(width), np.arange(height))
        
        # Apply curved distortion (slight dome effect)
        y_norm = (y - height/2) / (height/2)
        x_norm = (x - width/2) / (width/2)
        
        # Apply curvature
        curve_intensity = 0.05
        y_curved = y_norm * (1 + curve_intensity * x_norm**2)
        
        # Convert back to pixel coordinates
        x_new = x.astype(np.float32)
        y_new = (y_curved * height/2 + height/2).astype(np.float32)
        
        # Apply the distortion
        curved = cv2.remap(img_array, x_new, y_new, cv2.INTER_LINEAR)
        
        return Image.fromarray(curved)
    
    def _apply_zone_adjustments(self, img: Image.Image, zone_type: str, analysis: Dict) -> Image.Image:
        """Apply zone-specific color and brightness adjustments"""
        # Convert to RGBA if not already
        if img.mode != 'RGBA':
            img = img.convert('RGBA')
        
        # Apply adjustments based on zone type
        if 'sleeve' in zone_type:
            # Sleeves are slightly darker (shadow effect)
            enhancer = ImageEnhance.Brightness(img)
            img = enhancer.enhance(0.9)
        elif zone_type == 'hood':
            # Hood can be slightly brighter (light hits it)
            enhancer = ImageEnhance.Brightness(img)
            img = enhancer.enhance(1.1)
        
        return img
    
    def _generate_print_files(self, design: Image.Image, garment_name: str, 
                            base_filename: str) -> List[Dict]:
        """Generate print-ready files in various formats"""
        print_files = []
        base_name = os.path.splitext(base_filename)[0]
        
        # High-resolution PNG for printing (300 DPI)
        print_png = f"{base_name}_print_300dpi.png"
        print_path = os.path.join(app.config['OUTPUT_FOLDER'], print_png)
        design.save(print_path, 'PNG', dpi=(300, 300))
        print_files.append({
            'filename': print_png,
            'format': 'PNG',
            'dpi': 300,
            'purpose': 'High-quality printing'
        })
        
        # JPEG version for web preview
        web_jpg = f"{base_name}_preview.jpg"
        web_path = os.path.join(app.config['OUTPUT_FOLDER'], web_jpg)
        rgb_design = design.convert('RGB')
        rgb_design.save(web_path, 'JPEG', quality=85)
        print_files.append({
            'filename': web_jpg,
            'format': 'JPEG',
            'quality': 85,
            'purpose': 'Web preview'
        })
        
        return print_files

# Initialize the engine
print_engine = AllOverPrintEngine()

# Flask routes
@app.route('/')
def index():
    """Main application page"""
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_image():
    """Handle image upload and analysis"""
    try:
        if 'image' not in request.files:
            return jsonify({'error': 'No image file provided'}), 400
        
        file = request.files['image']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        # Validate file type
        if not file.filename.lower().endswith(tuple(print_engine.supported_formats)):
            return jsonify({'error': 'Unsupported file format'}), 400
        
        # Save uploaded file
        filename = secure_filename(file.filename)
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        unique_filename = f"{timestamp}_{uuid.uuid4().hex[:8]}_{filename}"
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], unique_filename)
        file.save(file_path)
        
        # Analyze the image
        analysis = print_engine.analyze_uploaded_image(file_path)
        
        return jsonify({
            'success': True,
            'filename': unique_filename,
            'file_path': file_path,
            'analysis': analysis
        })
        
    except Exception as e:
        logger.error(f"Upload error: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/generate', methods=['POST'])
def generate_design():
    """Generate all-over print design"""
    try:
        data = request.get_json()
        
        if not data or 'filename' not in data or 'garment_type' not in data:
            return jsonify({'error': 'Missing required parameters'}), 400
        
        filename = data['filename']
        garment_type = data['garment_type']
        options = data.get('options', {})
        
        # Build file path
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        
        if not os.path.exists(file_path):
            return jsonify({'error': 'Uploaded file not found'}), 404
        
        # Generate the design
        result = print_engine.generate_all_over_print(file_path, garment_type, options)
        
        return jsonify(result)
        
    except Exception as e:
        logger.error(f"Generation error: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/garments')
def get_garments():
    """Get available garment types"""
    garments = []
    for name, template in print_engine.garment_templates.items():
        garments.append({
            'id': name,
            'name': name.replace('_', ' ').title(),
            'zones': list(template.mapping_zones['mapping_zones'].keys())
        })
    
    return jsonify({'garments': garments})

@app.route('/download/<filename>')
def download_file(filename):
    """Download generated file"""
    try:
        file_path = os.path.join(app.config['OUTPUT_FOLDER'], filename)
        if os.path.exists(file_path):
            return send_file(file_path, as_attachment=True)
        else:
            return jsonify({'error': 'File not found'}), 404
    except Exception as e:
        logger.error(f"Download error: {e}")
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    # Create some example garment templates
    print("Creating example garment templates...")
    
    # This would normally load actual garment template images
    # For demo purposes, we'll create simple placeholder templates
    template_dir = app.config['TEMPLATES_FOLDER']
    
    for template_name in ['hoodie_front', 'hoodie_back', 't_shirt_front', 'tank_top']:
        template_path = os.path.join(template_dir, f'{template_name}.png')
        if not os.path.exists(template_path):
            # Create a simple placeholder template
            placeholder = Image.new('RGB', (800, 1000), (200, 200, 200))
            draw = ImageDraw.Draw(placeholder)
            draw.text((400, 500), template_name.replace('_', ' ').title(), 
                     fill=(0, 0, 0), anchor='mm')
            placeholder.save(template_path)
    
    print("All-Over Print Design System ready!")
    print("Visit http://localhost:5000 to start using the app")
    
    app.run(debug=True, host='0.0.0.0', port=5000)