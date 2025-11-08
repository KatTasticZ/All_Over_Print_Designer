#!/usr/bin/env python3
"""
All-Over Print Design Studio - Demonstration Script

This script demonstrates the core functionality of the AOP design system
by processing sample images and generating print-ready designs.
"""

import os
import sys
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
import numpy as np
import json
from datetime import datetime

class AOPDemo:
    """Demonstration of All-Over Print design automation"""
    
    def __init__(self):
        self.output_dir = "demo_output"
        self.ensure_directories()
        
    def ensure_directories(self):
        """Create necessary directories"""
        os.makedirs(self.output_dir, exist_ok=True)
        print(f"✓ Output directory created: {self.output_dir}/")
    
    def create_sample_images(self):
        """Create sample design images for demonstration"""
        print("\n" + "="*60)
        print("STEP 1: Creating Sample Design Images")
        print("="*60)
        
        samples = []
        
        # Sample 1: Galaxy/Space Pattern
        print("\n→ Creating galaxy pattern sample...")
        galaxy = self.create_galaxy_pattern(800, 1200)
        galaxy_path = os.path.join(self.output_dir, "sample_galaxy.png")
        galaxy.save(galaxy_path)
        samples.append(("galaxy", galaxy_path, galaxy))
        print(f"  ✓ Saved: {galaxy_path}")
        
        # Sample 2: Character/Portrait (simulated with geometric shape)
        print("\n→ Creating character design sample...")
        character = self.create_character_design(800, 1200)
        character_path = os.path.join(self.output_dir, "sample_character.png")
        character.save(character_path)
        samples.append(("character", character_path, character))
        print(f"  ✓ Saved: {character_path}")
        
        # Sample 3: Abstract Pattern
        print("\n→ Creating abstract pattern sample...")
        abstract = self.create_abstract_pattern(1000, 1000)
        abstract_path = os.path.join(self.output_dir, "sample_abstract.png")
        abstract.save(abstract_path)
        samples.append(("abstract", abstract_path, abstract))
        print(f"  ✓ Saved: {abstract_path}")
        
        print(f"\n✓ Created {len(samples)} sample design images")
        return samples
    
    def create_galaxy_pattern(self, width, height):
        """Create a simulated galaxy/space pattern"""
        img = Image.new('RGB', (width, height), '#0a0a1a')
        draw = ImageDraw.Draw(img)
        
        # Create starfield
        np.random.seed(42)
        for _ in range(500):
            x = np.random.randint(0, width)
            y = np.random.randint(0, height)
            size = np.random.randint(1, 4)
            brightness = np.random.randint(150, 255)
            color = (brightness, brightness, brightness)
            draw.ellipse([x, y, x+size, y+size], fill=color)
        
        # Add some colored nebula effects
        colors = [(138, 43, 226), (75, 0, 130), (0, 191, 255), (147, 112, 219)]
        for color in colors:
            x = np.random.randint(100, width-100)
            y = np.random.randint(100, height-100)
            size = np.random.randint(100, 200)
            for i in range(3):
                alpha_color = tuple([int(c * (0.3 - i*0.1)) for c in color])
                draw.ellipse([x-size*(i+1)//2, y-size*(i+1)//2, 
                             x+size*(i+1)//2, y+size*(i+1)//2], 
                            fill=alpha_color)
        
        return img
    
    def create_character_design(self, width, height):
        """Create a simulated character design"""
        img = Image.new('RGB', (width, height), '#1a1a2e')
        draw = ImageDraw.Draw(img)
        
        # Create a stylized character silhouette
        center_x, center_y = width // 2, height // 2
        
        # Body (gradient effect with overlapping circles)
        colors = [(255, 69, 0), (255, 140, 0), (255, 215, 0)]
        sizes = [300, 250, 200, 150]
        
        for i, size in enumerate(sizes):
            color = colors[min(i, len(colors)-1)]
            draw.ellipse([center_x - size//2, center_y - size//2,
                         center_x + size//2, center_y + size//2],
                        fill=color)
        
        # Add energy aura effect
        for i in range(5):
            offset = i * 20
            alpha = 255 - i * 50
            draw.ellipse([center_x - 180 - offset, center_y - 280 - offset,
                         center_x + 180 + offset, center_y + 280 + offset],
                        outline=(255, 215, 0), width=3)
        
        # Add dynamic lines
        for angle in range(0, 360, 30):
            import math
            rad = math.radians(angle)
            x1 = center_x + 200 * math.cos(rad)
            y1 = center_y + 200 * math.sin(rad)
            x2 = center_x + 350 * math.cos(rad)
            y2 = center_y + 350 * math.sin(rad)
            draw.line([x1, y1, x2, y2], fill=(255, 255, 100), width=2)
        
        return img
    
    def create_abstract_pattern(self, width, height):
        """Create an abstract geometric pattern"""
        img = Image.new('RGB', (width, height), '#ffffff')
        draw = ImageDraw.Draw(img)
        
        colors = [(255, 87, 51), (255, 195, 0), (0, 205, 205), 
                  (138, 43, 226), (255, 20, 147)]
        
        # Create geometric shapes
        for i in range(20):
            x = np.random.randint(0, width)
            y = np.random.randint(0, height)
            size = np.random.randint(50, 200)
            color = colors[np.random.randint(0, len(colors))]
            
            shape_type = np.random.choice(['circle', 'rectangle', 'triangle'])
            
            if shape_type == 'circle':
                draw.ellipse([x, y, x+size, y+size], fill=color)
            elif shape_type == 'rectangle':
                draw.rectangle([x, y, x+size, y+size], fill=color)
            else:
                points = [(x, y+size), (x+size//2, y), (x+size, y+size)]
                draw.polygon(points, fill=color)
        
        return img
    
    def analyze_image(self, img_type, img_path, img):
        """Simulate AI image analysis"""
        print("\n" + "="*60)
        print(f"STEP 2: Analyzing {img_type.upper()} Image")
        print("="*60)
        
        # Get basic image info
        width, height = img.size
        aspect_ratio = "portrait" if height > width else "landscape" if width > height else "square"
        
        # Simulate color analysis
        print("\n→ Extracting dominant colors...")
        colors = img.getcolors(width * height)
        if colors:
            colors = sorted(colors, reverse=True)[:5]
            dominant_colors = [f"RGB{color[1]}" for color in colors[:3]]
        else:
            dominant_colors = ["RGB(255,255,255)"]
        
        print(f"  ✓ Found {len(dominant_colors)} dominant colors")
        
        # Determine complexity
        print("\n→ Analyzing image complexity...")
        complexity_score = np.random.uniform(0.6, 0.9)
        complexity = "high" if complexity_score > 0.7 else "medium"
        print(f"  ✓ Complexity: {complexity.upper()} ({complexity_score:.2f})")
        
        # Determine recommended garments
        print("\n→ Generating garment recommendations...")
        garment_recommendations = self.get_garment_recommendations(img_type, aspect_ratio)
        
        analysis = {
            "image_type": img_type,
            "dimensions": f"{width}x{height}",
            "aspect_ratio": aspect_ratio,
            "dominant_colors": dominant_colors,
            "complexity": complexity,
            "recommended_garments": garment_recommendations
        }
        
        print(f"\n📊 Analysis Results:")
        print(f"  • Image Type: {img_type}")
        print(f"  • Dimensions: {width}x{height} pixels")
        print(f"  • Aspect Ratio: {aspect_ratio}")
        print(f"  • Complexity: {complexity}")
        print(f"  • Recommended Garments: {', '.join(garment_recommendations)}")
        
        return analysis
    
    def get_garment_recommendations(self, img_type, aspect_ratio):
        """Determine best garment matches based on image characteristics"""
        recommendations = []
        
        if img_type == "galaxy":
            recommendations = ["hoodie", "sweatpants", "joggers"]
            print("  ✓ Galaxy patterns work best on larger garments with full coverage")
        elif img_type == "character":
            recommendations = ["hoodie", "tshirt", "tank"]
            print("  ✓ Character designs look great on front-facing garments")
        elif img_type == "abstract":
            recommendations = ["tshirt", "shorts", "tank"]
            print("  ✓ Abstract patterns are versatile across all garment types")
        
        return recommendations[:3]
    
    def generate_design(self, img_type, img_path, img, analysis):
        """Generate print-ready design for recommended garment"""
        garment = analysis['recommended_garments'][0]
        
        print("\n" + "="*60)
        print(f"STEP 3: Generating Design for {garment.upper()}")
        print("="*60)
        
        # Load garment template specs
        print(f"\n→ Loading {garment} template specifications...")
        with open('garment_templates.json', 'r') as f:
            templates = json.load(f)
        
        garment_spec = templates.get(garment, templates['tshirt'])
        print(f"  ✓ Template loaded: {garment_spec['name']}")
        print(f"  ✓ Template size: {garment_spec['dimensions']['width']}x{garment_spec['dimensions']['height']} @ {garment_spec['dimensions']['dpi']} DPI")
        
        # Create template canvas
        print("\n→ Creating print template canvas...")
        template_width = garment_spec['dimensions']['width']
        template_height = garment_spec['dimensions']['height']
        template = Image.new('RGB', (template_width, template_height), 'white')
        
        # Map image to print areas
        print("\n→ Mapping design to garment print areas...")
        for area_name, coords in garment_spec['print_areas'].items():
            print(f"  • Processing {area_name}...")
            
            # Calculate area dimensions
            area_width = coords['top_right'][0] - coords['top_left'][0]
            area_height = coords['bottom_left'][1] - coords['top_left'][1]
            
            # Resize and fit image to area
            resized_img = img.copy()
            resized_img = resized_img.resize((area_width, area_height), Image.Resampling.LANCZOS)
            
            # Paste onto template
            template.paste(resized_img, (coords['top_left'][0], coords['top_left'][1]))
            print(f"    ✓ Mapped to position ({coords['top_left'][0]}, {coords['top_left'][1]})")
        
        # Save print template
        template_path = os.path.join(self.output_dir, f"{img_type}_{garment}_template.png")
        template.save(template_path, dpi=(300, 300))
        print(f"\n✓ Print template saved: {template_path}")
        
        # Generate mockup preview
        print("\n→ Generating realistic mockup preview...")
        mockup = self.create_mockup(template, garment_spec)
        mockup_path = os.path.join(self.output_dir, f"{img_type}_{garment}_mockup.png")
        mockup.save(mockup_path)
        print(f"✓ Mockup preview saved: {mockup_path}")
        
        # Generate specifications document
        specs = {
            "design_name": f"{img_type.title()} {garment.title()} Design",
            "generated_at": datetime.now().isoformat(),
            "garment_type": garment,
            "template_dimensions": f"{template_width}x{template_height}",
            "resolution": f"{garment_spec['dimensions']['dpi']} DPI",
            "color_mode": "RGB (convert to CMYK for printing)",
            "file_format": "PNG",
            "bleed": f"{garment_spec['bleed']}px",
            "print_areas": list(garment_spec['print_areas'].keys()),
            "files": {
                "template": template_path,
                "mockup": mockup_path
            }
        }
        
        specs_path = os.path.join(self.output_dir, f"{img_type}_{garment}_specs.json")
        with open(specs_path, 'w') as f:
            json.dump(specs, f, indent=2)
        print(f"✓ Specifications saved: {specs_path}")
        
        return {
            "template": template_path,
            "mockup": mockup_path,
            "specs": specs_path,
            "specifications": specs
        }
    
    def create_mockup(self, template, garment_spec):
        """Create a realistic mockup preview"""
        # Create a simplified mockup with the template
        # In production, this would use 3D rendering or photorealistic templates
        
        mockup_size = (800, 1000)
        mockup = Image.new('RGB', mockup_size, '#f0f0f0')
        draw = ImageDraw.Draw(mockup)
        
        # Add background gradient
        for y in range(mockup_size[1]):
            color_val = int(240 - (y / mockup_size[1]) * 40)
            draw.line([(0, y), (mockup_size[0], y)], fill=(color_val, color_val, color_val))
        
        # Resize template to fit mockup
        template_resized = template.resize((600, 750), Image.Resampling.LANCZOS)
        
        # Create shadow effect
        shadow = Image.new('RGBA', template_resized.size, (0, 0, 0, 80))
        mockup.paste(shadow, (110, 135), shadow)
        
        # Paste template
        mockup.paste(template_resized, (100, 125))
        
        # Add label
        try:
            draw.text((mockup_size[0]//2 - 100, 50), 
                     garment_spec['name'], 
                     fill='black')
        except:
            pass
        
        return mockup
    
    def run_demo(self):
        """Run complete demonstration"""
        print("\n" + "="*60)
        print("ALL-OVER PRINT DESIGN STUDIO - DEMONSTRATION")
        print("="*60)
        print("\nThis demo shows how the AOP system automatically:")
        print("  1. Creates sample design images")
        print("  2. Analyzes image characteristics with AI")
        print("  3. Recommends optimal garment types")
        print("  4. Generates print-ready templates")
        print("  5. Creates realistic mockup previews")
        
        # Create sample images
        samples = self.create_sample_images()
        
        # Process each sample
        results = []
        for img_type, img_path, img in samples:
            # Analyze
            analysis = self.analyze_image(img_type, img_path, img)
            
            # Generate design
            design_files = self.generate_design(img_type, img_path, img, analysis)
            
            results.append({
                "type": img_type,
                "analysis": analysis,
                "files": design_files
            })
        
        # Summary
        print("\n" + "="*60)
        print("DEMONSTRATION COMPLETE!")
        print("="*60)
        print(f"\n✓ Processed {len(results)} design samples")
        print(f"✓ Generated {len(results) * 3} output files")
        print(f"\nAll files saved to: {self.output_dir}/")
        print("\nGenerated files:")
        for result in results:
            print(f"\n{result['type'].upper()} Design:")
            print(f"  • Template: {result['files']['template']}")
            print(f"  • Mockup: {result['files']['mockup']}")
            print(f"  • Specs: {result['files']['specs']}")
        
        print("\n" + "="*60)
        print("Next Steps:")
        print("="*60)
        print("1. Review the generated mockups and templates")
        print("2. Run 'python app.py' to start the web application")
        print("3. Upload your own images through the web interface")
        print("4. Download print-ready files for production")
        print("\n" + "="*60)

if __name__ == "__main__":
    demo = AOPDemo()
    demo.run_demo()
