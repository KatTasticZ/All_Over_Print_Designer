#!/usr/bin/env python3
"""
All-Over Print Design Automation System
=====================================

This system automatically maps user-uploaded images onto clothing templates
with intelligent sizing, positioning, and distortion for realistic all-over prints.

Features:
- Automatic image-to-garment mapping
- Smart scaling and positioning
- Perspective correction for 3D garments
- Multiple garment template support
- Export-ready print files

Author: SuperCool AI - Built by Famous Labs
"""

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
import math
import json
from pathlib import Path
from typing import Tuple, List, Dict, Optional
from dataclasses import dataclass
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class GarmentTemplate:
    """Defines a garment template with mapping coordinates"""
    name: str
    front_mask: np.ndarray  # Mask defining printable area
    back_mask: Optional[np.ndarray] = None
    sleeve_masks: Optional[List[np.ndarray]] = None
    mapping_points: Optional[Dict] = None  # Key points for perspective mapping
    print_dimensions: Tuple[int, int] = (3000, 3000)  # High-res for printing

@dataclass
class DesignResult:
    """Result of the design mapping process"""
    front_design: np.ndarray
    back_design: Optional[np.ndarray] = None
    sleeve_designs: Optional[List[np.ndarray]] = None
    print_files: List[str] = None
    mockup_image: Optional[np.ndarray] = None

class AllOverPrintDesigner:
    """Main class for automated all-over print design generation"""
    
    def __init__(self, templates_dir: str = "garment_templates"):
        self.templates_dir = Path(templates_dir)
        self.garment_templates = {}
        self.load_garment_templates()
    
    def load_garment_templates(self):
        """Load predefined garment templates"""
        # Create default templates if directory doesn't exist
        if not self.templates_dir.exists():
            self.templates_dir.mkdir(parents=True, exist_ok=True)
            self._create_default_templates()
        
        # Load existing templates
        for template_file in self.templates_dir.glob("*.json"):
            self._load_template(template_file)
    
    def _create_default_templates(self):
        """Create default garment templates"""
        templates = {
            "hoodie": self._create_hoodie_template(),
            "t_shirt": self._create_tshirt_template(),
            "tank_top": self._create_tank_template(),
            "long_sleeve": self._create_longsleeve_template()
        }
        
        for name, template_data in templates.items():
            template_file = self.templates_dir / f"{name}.json"
            with open(template_file, 'w') as f:
                json.dump(template_data, f, indent=2)
            logger.info(f"Created template: {name}")
    
    def _create_hoodie_template(self) -> Dict:
        """Create hoodie template with front, back, and hood mapping"""
        return {
            "name": "hoodie",
            "front_area": {
                "points": [(150, 100), (450, 100), (500, 600), (100, 600)],
                "center": (300, 350)
            },
            "back_area": {
                "points": [(150, 80), (450, 80), (500, 620), (100, 620)],
                "center": (300, 350)
            },
            "sleeves": [
                {"points": [(50, 150), (150, 120), (180, 400), (20, 430)]},
                {"points": [(450, 120), (550, 150), (580, 430), (420, 400)]}
            ],
            "hood": {
                "points": [(200, 50), (400, 50), (450, 150), (150, 150)]
            },
            "print_dpi": 300,
            "bleed_area": 10  # mm
        }
    
    def _create_tshirt_template(self) -> Dict:
        """Create t-shirt template"""
        return {
            "name": "t_shirt",
            "front_area": {
                "points": [(150, 120), (450, 120), (480, 500), (120, 500)],
                "center": (300, 310)
            },
            "back_area": {
                "points": [(150, 100), (450, 100), (480, 520), (120, 520)],
                "center": (300, 310)
            },
            "sleeves": [
                {"points": [(80, 160), (150, 140), (170, 280), (50, 300)]},
                {"points": [(450, 140), (520, 160), (550, 300), (430, 280)]}
            ],
            "print_dpi": 300,
            "bleed_area": 10
        }
    
    def _create_tank_template(self) -> Dict:
        """Create tank top template"""
        return {
            "name": "tank_top",
            "front_area": {
                "points": [(180, 120), (420, 120), (450, 500), (150, 500)],
                "center": (300, 310)
            },
            "back_area": {
                "points": [(180, 100), (420, 100), (450, 520), (150, 520)],
                "center": (300, 310)
            },
            "print_dpi": 300,
            "bleed_area": 8
        }
    
    def _create_longsleeve_template(self) -> Dict:
        """Create long sleeve template"""
        return {
            "name": "long_sleeve",
            "front_area": {
                "points": [(150, 120), (450, 120), (480, 500), (120, 500)],
                "center": (300, 310)
            },
            "back_area": {
                "points": [(150, 100), (450, 100), (480, 520), (120, 520)],
                "center": (300, 310)
            },
            "sleeves": [
                {"points": [(20, 160), (150, 140), (170, 450), (10, 470)]},
                {"points": [(450, 140), (580, 160), (590, 470), (430, 450)]}
            ],
            "print_dpi": 300,
            "bleed_area": 10
        }
    
    def analyze_uploaded_image(self, image_path: str) -> Dict:
        """Analyze uploaded image to determine optimal mapping strategy"""
        img = cv2.imread(image_path)
        if img is None:
            raise ValueError(f"Could not load image: {image_path}")
        
        # Convert to RGB for analysis
        img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        height, width = img_rgb.shape[:2]
        
        # Analyze image characteristics
        analysis = {
            "dimensions": (width, height),
            "aspect_ratio": width / height,
            "has_transparency": self._check_transparency(image_path),
            "dominant_colors": self._extract_dominant_colors(img_rgb),
            "complexity": self._calculate_complexity(img_rgb),
            "optimal_orientation": self._determine_orientation(img_rgb),
            "recommended_garments": self._recommend_garments(img_rgb)
        }
        
        return analysis
    
    def _check_transparency(self, image_path: str) -> bool:
        """Check if image has transparency channel"""
        try:
            with Image.open(image_path) as img:
                return img.mode in ('RGBA', 'LA') or 'transparency' in img.info
        except:
            return False
    
    def _extract_dominant_colors(self, img: np.ndarray, k: int = 5) -> List[Tuple[int, int, int]]:
        """Extract dominant colors using k-means clustering"""
        # Reshape image to be a list of pixels
        pixels = img.reshape((-1, 3))
        pixels = np.float32(pixels)
        
        # Apply k-means clustering
        criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 10, 1.0)
        _, labels, centers = cv2.kmeans(pixels, k, None, criteria, 10, cv2.KMEANS_RANDOM_CENTERS)
        
        # Convert centers to integers and return as list of tuples
        centers = np.uint8(centers)
        return [tuple(color) for color in centers]
    
    def _calculate_complexity(self, img: np.ndarray) -> float:
        """Calculate image complexity based on edge density"""
        gray = cv2.cvtColor(img, cv2.COLOR_RGB2GRAY)
        edges = cv2.Canny(gray, 50, 150)
        complexity = np.sum(edges > 0) / edges.size
        return complexity
    
    def _determine_orientation(self, img: np.ndarray) -> str:
        """Determine optimal orientation for the image"""
        height, width = img.shape[:2]
        
        if width > height * 1.3:
            return "landscape"
        elif height > width * 1.3:
            return "portrait"
        else:
            return "square"
    
    def _recommend_garments(self, img: np.ndarray) -> List[str]:
        """Recommend suitable garments based on image characteristics"""
        height, width = img.shape[:2]
        aspect_ratio = width / height
        
        recommendations = []
        
        # Universal recommendations
        recommendations.extend(["hoodie", "t_shirt"])
        
        # Based on aspect ratio
        if 0.7 <= aspect_ratio <= 1.4:  # Square-ish images
            recommendations.extend(["tank_top"])
        
        if aspect_ratio > 1.2:  # Landscape images
            recommendations.extend(["long_sleeve"])
        
        return recommendations
    
    def generate_all_over_design(self, image_path: str, garment_type: str, 
                                options: Dict = None) -> DesignResult:
        """Generate all-over print design for specified garment"""
        if options is None:
            options = {}
        
        # Load and analyze image
        analysis = self.analyze_uploaded_image(image_path)
        template = self._load_garment_template(garment_type)
        
        # Load user image
        user_img = cv2.imread(image_path)
        user_img_rgb = cv2.cvtColor(user_img, cv2.COLOR_BGR2RGB)
        
        logger.info(f"Processing {garment_type} design for image: {Path(image_path).name}")
        
        # Generate front design
        front_design = self._map_image_to_area(
            user_img_rgb, 
            template["front_area"],
            analysis,
            options.get("front_options", {})
        )
        
        # Generate back design if template has back area
        back_design = None
        if "back_area" in template:
            back_design = self._map_image_to_area(
                user_img_rgb,
                template["back_area"],
                analysis,
                options.get("back_options", {})
            )
        
        # Generate sleeve designs if template has sleeves
        sleeve_designs = None
        if "sleeves" in template:
            sleeve_designs = []
            for i, sleeve_area in enumerate(template["sleeves"]):
                sleeve_design = self._map_image_to_area(
                    user_img_rgb,
                    sleeve_area,
                    analysis,
                    options.get(f"sleeve_{i}_options", {})
                )
                sleeve_designs.append(sleeve_design)
        
        # Create print-ready files
        print_files = self._generate_print_files(
            front_design, back_design, sleeve_designs, 
            template, garment_type
        )
        
        # Generate mockup preview
        mockup = self._create_mockup_preview(
            front_design, back_design, sleeve_designs, 
            garment_type
        )
        
        return DesignResult(
            front_design=front_design,
            back_design=back_design,
            sleeve_designs=sleeve_designs,
            print_files=print_files,
            mockup_image=mockup
        )
    
    def _map_image_to_area(self, img: np.ndarray, area_config: Dict, 
                          analysis: Dict, options: Dict) -> np.ndarray:
        """Map user image to specific garment area with intelligent scaling"""
        
        # Extract area parameters
        points = np.array(area_config["points"], dtype=np.float32)
        center = area_config.get("center", self._calculate_centroid(points))
        
        # Determine target dimensions
        area_width = int(np.max(points[:, 0]) - np.min(points[:, 0]))
        area_height = int(np.max(points[:, 1]) - np.min(points[:, 1]))
        
        # Apply intelligent scaling based on image and area characteristics
        scaled_img = self._intelligent_scale(img, (area_width, area_height), analysis, options)
        
        # Apply perspective correction if needed
        if len(points) == 4:  # Quadrilateral area
            mapped_img = self._apply_perspective_mapping(scaled_img, points)
        else:
            mapped_img = scaled_img
        
        # Apply distortion for 3D garment effect
        if options.get("apply_3d_effect", True):
            mapped_img = self._apply_garment_distortion(mapped_img, area_config)
        
        return mapped_img
    
    def _intelligent_scale(self, img: np.ndarray, target_size: Tuple[int, int], 
                          analysis: Dict, options: Dict) -> np.ndarray:
        """Intelligently scale image based on content and target area"""
        
        img_height, img_width = img.shape[:2]
        target_width, target_height = target_size
        
        # Calculate scaling factors
        scale_x = target_width / img_width
        scale_y = target_height / img_height
        
        # Determine scaling strategy
        strategy = options.get("scaling_strategy", "auto")
        
        if strategy == "auto":
            # Choose strategy based on image characteristics
            if analysis["complexity"] > 0.3:  # High detail image
                strategy = "fit"  # Preserve details
            else:
                strategy = "fill"  # Maximize coverage
        
        if strategy == "fit":
            # Fit entire image maintaining aspect ratio
            scale = min(scale_x, scale_y)
            new_width = int(img_width * scale)
            new_height = int(img_height * scale)
        elif strategy == "fill":
            # Fill entire area, may crop image
            scale = max(scale_x, scale_y)
            new_width = int(img_width * scale)
            new_height = int(img_height * scale)
        elif strategy == "stretch":
            # Stretch to fill exactly (may distort)
            new_width = target_width
            new_height = target_height
        else:
            # Default to fit
            scale = min(scale_x, scale_y)
            new_width = int(img_width * scale)
            new_height = int(img_height * scale)
        
        # Resize image
        resized = cv2.resize(img, (new_width, new_height), interpolation=cv2.INTER_LANCZOS4)
        
        # Create target canvas
        canvas = np.zeros((target_height, target_width, 3), dtype=np.uint8)
        
        # Center image on canvas
        start_y = (target_height - new_height) // 2
        start_x = (target_width - new_width) // 2
        end_y = start_y + new_height
        end_x = start_x + new_width
        
        # Handle cropping if image is larger than canvas
        if new_height > target_height or new_width > target_width:
            crop_start_y = max(0, (new_height - target_height) // 2)
            crop_start_x = max(0, (new_width - target_width) // 2)
            crop_end_y = crop_start_y + min(target_height, new_height)
            crop_end_x = crop_start_x + min(target_width, new_width)
            
            cropped = resized[crop_start_y:crop_end_y, crop_start_x:crop_end_x]
            
            start_y = max(0, start_y)
            start_x = max(0, start_x)
            end_y = start_y + cropped.shape[0]
            end_x = start_x + cropped.shape[1]
            
            canvas[start_y:end_y, start_x:end_x] = cropped
        else:
            canvas[start_y:end_y, start_x:end_x] = resized
        
        return canvas
    
    def _apply_perspective_mapping(self, img: np.ndarray, target_points: np.ndarray) -> np.ndarray:
        """Apply perspective transformation to map image to quadrilateral area"""
        
        h, w = img.shape[:2]
        
        # Source points (corners of original image)
        src_points = np.array([
            [0, 0],
            [w-1, 0],
            [w-1, h-1],
            [0, h-1]
        ], dtype=np.float32)
        
        # Calculate perspective transformation matrix
        matrix = cv2.getPerspectiveTransform(src_points, target_points)
        
        # Apply transformation
        result_width = int(np.max(target_points[:, 0]))
        result_height = int(np.max(target_points[:, 1]))
        
        warped = cv2.warpPerspective(img, matrix, (result_width, result_height))
        
        return warped
    
    def _apply_garment_distortion(self, img: np.ndarray, area_config: Dict) -> np.ndarray:
        """Apply subtle 3D distortion to simulate garment curves"""
        
        h, w = img.shape[:2]
        
        # Create distortion maps for subtle 3D effect
        map_x = np.zeros((h, w), dtype=np.float32)
        map_y = np.zeros((h, w), dtype=np.float32)
        
        # Parameters for distortion
        curve_strength = area_config.get("curve_strength", 0.02)
        center_x, center_y = w // 2, h // 2
        
        for y in range(h):
            for x in range(w):
                # Calculate distance from center
                dx = (x - center_x) / center_x
                dy = (y - center_y) / center_y
                
                # Apply barrel distortion for garment curve effect
                r2 = dx*dx + dy*dy
                distortion = 1 + curve_strength * r2
                
                map_x[y, x] = x + dx * distortion * 5
                map_y[y, x] = y + dy * distortion * 3
        
        # Apply distortion
        distorted = cv2.remap(img, map_x, map_y, cv2.INTER_LINEAR)
        
        return distorted
    
    def _generate_print_files(self, front_design: np.ndarray, back_design: Optional[np.ndarray],
                             sleeve_designs: Optional[List[np.ndarray]], template: Dict,
                             garment_type: str) -> List[str]:
        """Generate high-resolution print-ready files"""
        
        print_files = []
        dpi = template.get("print_dpi", 300)
        
        # Generate front print file
        if front_design is not None:
            front_file = f"{garment_type}_front_print.png"
            self._save_print_file(front_design, front_file, dpi)
            print_files.append(front_file)
        
        # Generate back print file
        if back_design is not None:
            back_file = f"{garment_type}_back_print.png"
            self._save_print_file(back_design, back_file, dpi)
            print_files.append(back_file)
        
        # Generate sleeve print files
        if sleeve_designs:
            for i, sleeve_design in enumerate(sleeve_designs):
                sleeve_file = f"{garment_type}_sleeve_{i+1}_print.png"
                self._save_print_file(sleeve_design, sleeve_file, dpi)
                print_files.append(sleeve_file)
        
        return print_files
    
    def _save_print_file(self, design: np.ndarray, filename: str, dpi: int):
        """Save design as high-resolution print file"""
        
        # Convert to PIL Image for better quality control
        pil_img = Image.fromarray(design)
        
        # Enhance for printing
        enhancer = ImageEnhance.Sharpness(pil_img)
        pil_img = enhancer.enhance(1.2)  # Slight sharpening
        
        # Save with print metadata
        pil_img.save(filename, "PNG", dpi=(dpi, dpi), optimize=True)
        logger.info(f"Saved print file: {filename} ({dpi} DPI)")
    
    def _create_mockup_preview(self, front_design: np.ndarray, back_design: Optional[np.ndarray],
                              sleeve_designs: Optional[List[np.ndarray]], garment_type: str) -> np.ndarray:
        """Create a mockup preview of the designed garment"""
        
        # Create a simple mockup (in a real app, you'd use 3D garment templates)
        mockup_width, mockup_height = 800, 600
        mockup = np.ones((mockup_height, mockup_width, 3), dtype=np.uint8) * 240  # Light gray background
        
        # Add front design to mockup
        if front_design is not None:
            # Scale design to fit mockup
            design_height, design_width = front_design.shape[:2]
            scale = min(300 / design_width, 400 / design_height)
            new_width = int(design_width * scale)
            new_height = int(design_height * scale)
            
            scaled_design = cv2.resize(front_design, (new_width, new_height))
            
            # Position on mockup
            start_x = (mockup_width - new_width) // 2
            start_y = (mockup_height - new_height) // 2
            
            mockup[start_y:start_y+new_height, start_x:start_x+new_width] = scaled_design
        
        # Add garment outline/shadow effect
        mockup = self._add_garment_outline(mockup, garment_type)
        
        return mockup
    
    def _add_garment_outline(self, mockup: np.ndarray, garment_type: str) -> np.ndarray:
        """Add garment outline to mockup for better visualization"""
        
        # Simple outline effect (in real app, use proper garment templates)
        overlay = mockup.copy()
        
        # Draw simple garment shape
        h, w = mockup.shape[:2]
        center_x, center_y = w // 2, h // 2
        
        if garment_type == "hoodie":
            # Draw hoodie outline
            pts = np.array([
                [center_x - 150, center_y - 180],
                [center_x + 150, center_y - 180],
                [center_x + 180, center_y + 200],
                [center_x - 180, center_y + 200]
            ], np.int32)
        else:
            # Draw basic shirt outline
            pts = np.array([
                [center_x - 140, center_y - 160],
                [center_x + 140, center_y - 160],
                [center_x + 160, center_y + 180],
                [center_x - 160, center_y + 180]
            ], np.int32)
        
        cv2.fillPoly(overlay, [pts], (200, 200, 200))
        
        # Blend with original
        alpha = 0.3
        mockup = cv2.addWeighted(mockup, 1 - alpha, overlay, alpha, 0)
        
        return mockup
    
    def _load_garment_template(self, garment_type: str) -> Dict:
        """Load garment template configuration"""
        template_file = self.templates_dir / f"{garment_type}.json"
        
        if not template_file.exists():
            raise ValueError(f"Template not found: {garment_type}")
        
        with open(template_file, 'r') as f:
            return json.load(f)
    
    def _calculate_centroid(self, points: np.ndarray) -> Tuple[float, float]:
        """Calculate centroid of polygon points"""
        return float(np.mean(points[:, 0])), float(np.mean(points[:, 1]))

def create_sample_app():
    """Create a sample Flask web application"""
    
    app_code = '''
from flask import Flask, request, jsonify, render_template, send_file
from werkzeug.utils import secure_filename
import os
import uuid
from all_over_print_app import AllOverPrintDesigner
import cv2
import json

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['RESULTS_FOLDER'] = 'results'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Ensure directories exist
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs(app.config['RESULTS_FOLDER'], exist_ok=True)

# Initialize designer
designer = AllOverPrintDesigner()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/analyze', methods=['POST'])
def analyze_image():
    """Analyze uploaded image and provide recommendations"""
    if 'image' not in request.files:
        return jsonify({'error': 'No image uploaded'}), 400
    
    file = request.files['image']
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    # Save uploaded file
    filename = secure_filename(file.filename)
    unique_filename = f"{uuid.uuid4()}_{filename}"
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], unique_filename)
    file.save(filepath)
    
    try:
        # Analyze image
        analysis = designer.analyze_uploaded_image(filepath)
        
        return jsonify({
            'success': True,
            'analysis': analysis,
            'file_id': unique_filename
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/generate', methods=['POST'])
def generate_design():
    """Generate all-over print design"""
    data = request.get_json()
    
    if not data or 'file_id' not in data or 'garment_type' not in data:
        return jsonify({'error': 'Missing required parameters'}), 400
    
    file_id = data['file_id']
    garment_type = data['garment_type']
    options = data.get('options', {})
    
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], file_id)
    
    if not os.path.exists(filepath):
        return jsonify({'error': 'File not found'}), 404
    
    try:
        # Generate design
        result = designer.generate_all_over_design(filepath, garment_type, options)
        
        # Save results
        result_id = str(uuid.uuid4())
        result_dir = os.path.join(app.config['RESULTS_FOLDER'], result_id)
        os.makedirs(result_dir, exist_ok=True)
        
        # Save mockup
        mockup_path = os.path.join(result_dir, 'mockup.png')
        cv2.imwrite(mockup_path, cv2.cvtColor(result.mockup_image, cv2.COLOR_RGB2BGR))
        
        # Save print files
        saved_files = []
        for print_file in result.print_files:
            new_path = os.path.join(result_dir, print_file)
            os.rename(print_file, new_path)  # Move to result directory
            saved_files.append(print_file)
        
        return jsonify({
            'success': True,
            'result_id': result_id,
            'mockup_url': f'/api/result/{result_id}/mockup.png',
            'print_files': saved_files,
            'download_url': f'/api/download/{result_id}'
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/result/<result_id>/<filename>')
def get_result_file(result_id, filename):
    """Serve result files"""
    filepath = os.path.join(app.config['RESULTS_FOLDER'], result_id, filename)
    if os.path.exists(filepath):
        return send_file(filepath)
    return "File not found", 404

@app.route('/api/download/<result_id>')
def download_results(result_id):
    """Download all result files as ZIP"""
    import zipfile
    import io
    
    result_dir = os.path.join(app.config['RESULTS_FOLDER'], result_id)
    if not os.path.exists(result_dir):
        return "Results not found", 404
    
    # Create ZIP file in memory
    zip_buffer = io.BytesIO()
    with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zip_file:
        for filename in os.listdir(result_dir):
            file_path = os.path.join(result_dir, filename)
            zip_file.write(file_path, filename)
    
    zip_buffer.seek(0)
    
    return send_file(
        zip_buffer,
        mimetype='application/zip',
        as_attachment=True,
        download_name=f'all_over_print_design_{result_id}.zip'
    )

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
'''
    
    with open('flask_app.py', 'w') as f:
        f.write(app_code)
    
    logger.info("Created Flask web application: flask_app.py")

# Example usage
if __name__ == "__main__":
    # Initialize designer
    designer = AllOverPrintDesigner()
    
    # Create sample app
    create_sample_app()
    
    print("✅ All-Over Print Designer system created!")
    print("\nFeatures:")
    print("- Automatic image-to-garment mapping")
    print("- Smart scaling and positioning")
    print("- Multiple garment templates (hoodie, t-shirt, tank, long sleeve)")
    print("- Print-ready file generation")
    print("- 3D mockup previews")
    print("- Web API for integration")
    
    print("\nFiles created:")
    print("- all_over_print_app.py (main system)")
    print("- flask_app.py (web application)")
    print("- garment_templates/ (template definitions)")