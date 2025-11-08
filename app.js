// All-Over Print Design Studio - Main Application JavaScript

class AOPDesignApp {
    constructor() {
        this.uploadedImage = null;
        this.selectedGarment = null;
        this.currentStep = 1;
        this.designResults = null;
        
        this.init();
    }

    init() {
        this.setupEventListeners();
        this.setupDragAndDrop();
    }

    setupEventListeners() {
        // Upload section
        document.getElementById('browse-btn').addEventListener('click', () => {
            document.getElementById('file-input').click();
        });

        document.getElementById('file-input').addEventListener('change', (e) => {
            this.handleFileSelect(e.target.files[0]);
        });

        document.getElementById('change-image-btn')?.addEventListener('click', () => {
            this.resetToUpload();
        });

        document.getElementById('analyze-btn')?.addEventListener('click', () => {
            this.analyzeImage();
        });

        // Garment selection
        document.querySelectorAll('.garment-card').forEach(card => {
            card.addEventListener('click', () => {
                this.selectGarment(card.dataset.garment);
            });
        });

        // Customization options
        document.getElementById('scale-slider')?.addEventListener('input', (e) => {
            document.getElementById('scale-value').textContent = e.target.value + '%';
        });

        document.getElementById('saturation-slider')?.addEventListener('input', (e) => {
            document.getElementById('saturation-value').textContent = e.target.value + '%';
        });

        document.getElementById('generate-btn')?.addEventListener('click', () => {
            this.generateDesign();
        });

        // Preview section
        document.getElementById('back-to-garments')?.addEventListener('click', () => {
            this.goToStep(2);
        });

        document.getElementById('start-over-btn')?.addEventListener('click', () => {
            this.startOver();
        });

        document.getElementById('download-all-btn')?.addEventListener('click', () => {
            this.downloadAll();
        });

        // Download buttons
        document.querySelectorAll('.btn-download').forEach(btn => {
            btn.addEventListener('click', (e) => {
                this.downloadFile(e.target.dataset.download);
            });
        });
    }

    setupDragAndDrop() {
        const uploadArea = document.getElementById('upload-area');

        uploadArea.addEventListener('dragover', (e) => {
            e.preventDefault();
            uploadArea.classList.add('drag-over');
        });

        uploadArea.addEventListener('dragleave', () => {
            uploadArea.classList.remove('drag-over');
        });

        uploadArea.addEventListener('drop', (e) => {
            e.preventDefault();
            uploadArea.classList.remove('drag-over');
            
            const file = e.dataTransfer.files[0];
            if (file && file.type.startsWith('image/')) {
                this.handleFileSelect(file);
            }
        });

        uploadArea.addEventListener('click', () => {
            document.getElementById('file-input').click();
        });
    }

    handleFileSelect(file) {
        if (!file || !file.type.startsWith('image/')) {
            this.showError('Please select a valid image file');
            return;
        }

        if (file.size > 10 * 1024 * 1024) {
            this.showError('File size must be less than 10MB');
            return;
        }

        this.uploadedImage = file;
        this.displayImagePreview(file);
    }

    displayImagePreview(file) {
        const reader = new FileReader();
        reader.onload = (e) => {
            const preview = document.getElementById('preview-img');
            preview.src = e.target.result;

            // Get image dimensions
            const img = new Image();
            img.onload = () => {
                const info = document.getElementById('image-info');
                info.innerHTML = `
                    <strong>File:</strong> ${file.name}<br>
                    <strong>Size:</strong> ${(file.size / 1024).toFixed(2)} KB<br>
                    <strong>Dimensions:</strong> ${img.width} × ${img.height} px
                `;
            };
            img.src = e.target.result;

            // Show preview section
            document.getElementById('upload-area').style.display = 'none';
            document.getElementById('image-preview').style.display = 'block';
        };
        reader.readAsDataURL(file);
    }

    async analyzeImage() {
        const formData = new FormData();
        formData.append('image', this.uploadedImage);

        try {
            this.showLoading('Analyzing image...');

            const response = await fetch('/api/analyze', {
                method: 'POST',
                body: formData
            });

            if (!response.ok) {
                throw new Error('Analysis failed');
            }

            const data = await response.json();
            this.displayGarmentRecommendations(data);
            this.goToStep(2);

        } catch (error) {
            console.error('Analysis error:', error);
            this.showError('Failed to analyze image. Please try again.');
        } finally {
            this.hideLoading();
        }
    }

    displayGarmentRecommendations(data) {
        const recommendation = document.getElementById('ai-recommendation');
        
        if (data.recommended_garments && data.recommended_garments.length > 0) {
            recommendation.textContent = `AI Recommendation: Based on your image's ${data.analysis.image_type} content and ${data.analysis.aspect_ratio} aspect ratio, we suggest: ${data.recommended_garments.join(', ')}`;
            recommendation.style.display = 'block';

            // Highlight recommended garments
            document.querySelectorAll('.garment-card').forEach(card => {
                const garmentType = card.dataset.garment;
                const badge = card.querySelector('.recommended-badge');
                
                if (data.recommended_garments.includes(garmentType)) {
                    badge.style.display = 'block';
                    card.style.order = '-1'; // Move to front
                }
            });
        }
    }

    selectGarment(garmentType) {
        // Remove previous selection
        document.querySelectorAll('.garment-card').forEach(card => {
            card.classList.remove('selected');
        });

        // Select new garment
        const selectedCard = document.querySelector(`[data-garment="${garmentType}"]`);
        selectedCard.classList.add('selected');

        this.selectedGarment = garmentType;

        // Show customization panel
        document.getElementById('customization-panel').style.display = 'block';
        
        // Scroll to customization
        document.getElementById('customization-panel').scrollIntoView({ 
            behavior: 'smooth', 
            block: 'nearest' 
        });
    }

    async generateDesign() {
        if (!this.uploadedImage || !this.selectedGarment) {
            this.showError('Please select a garment type');
            return;
        }

        const formData = new FormData();
        formData.append('image', this.uploadedImage);
        formData.append('garment_type', this.selectedGarment);
        formData.append('position', document.getElementById('position-select').value);
        formData.append('scale', document.getElementById('scale-slider').value / 100);
        formData.append('rotation', document.getElementById('orientation-select').value);
        formData.append('saturation', document.getElementById('saturation-slider').value / 100);

        try {
            this.goToStep(3);
            this.showGenerationProgress();

            const response = await fetch('/api/generate', {
                method: 'POST',
                body: formData
            });

            if (!response.ok) {
                throw new Error('Generation failed');
            }

            const data = await response.json();
            this.designResults = data;
            this.displayResults(data);

        } catch (error) {
            console.error('Generation error:', error);
            this.showError('Failed to generate design. Please try again.');
            this.goToStep(2);
        }
    }

    showGenerationProgress() {
        const loadingState = document.getElementById('loading-state');
        const results = document.getElementById('results');
        const statusText = document.getElementById('loading-status');
        const progressFill = document.getElementById('progress-fill');

        loadingState.style.display = 'block';
        results.style.display = 'none';

        // Simulate progress
        const steps = [
            { progress: 20, text: 'Analyzing image characteristics...' },
            { progress: 40, text: 'Loading garment template...' },
            { progress: 60, text: 'Applying AI-powered mapping...' },
            { progress: 80, text: 'Optimizing print layout...' },
            { progress: 100, text: 'Generating mockup preview...' }
        ];

        let currentStep = 0;
        const interval = setInterval(() => {
            if (currentStep < steps.length) {
                progressFill.style.width = steps[currentStep].progress + '%';
                statusText.textContent = steps[currentStep].text;
                currentStep++;
            } else {
                clearInterval(interval);
            }
        }, 800);
    }

    displayResults(data) {
        setTimeout(() => {
            const loadingState = document.getElementById('loading-state');
            const results = document.getElementById('results');

            loadingState.style.display = 'none';
            results.style.display = 'block';

            // Display preview images
            if (data.mockup_url) {
                document.getElementById('mockup-preview').src = data.mockup_url;
            }
            if (data.template_url) {
                document.getElementById('template-preview').src = data.template_url;
            }

            // Display technical specs
            this.displayTechnicalSpecs(data.specifications || {});

        }, 500);
    }

    displayTechnicalSpecs(specs) {
        const specsGrid = document.getElementById('specs-grid');
        const specItems = [
            { label: 'Print Resolution', value: specs.resolution || '300 DPI' },
            { label: 'Color Mode', value: specs.color_mode || 'CMYK' },
            { label: 'File Format', value: specs.file_format || 'PNG' },
            { label: 'Template Size', value: specs.template_size || 'Custom' },
            { label: 'Garment Type', value: this.selectedGarment.toUpperCase() },
            { label: 'Design Coverage', value: specs.coverage || 'Full Coverage' }
        ];

        specsGrid.innerHTML = specItems.map(item => `
            <div class="spec-item">
                <div class="spec-label">${item.label}</div>
                <div class="spec-value">${item.value}</div>
            </div>
        `).join('');
    }

    downloadFile(fileType) {
        if (!this.designResults) return;

        const url = fileType === 'mockup' 
            ? this.designResults.mockup_url 
            : this.designResults.template_url;

        if (url) {
            const link = document.createElement('a');
            link.href = url;
            link.download = `aop_${fileType}_${Date.now()}.png`;
            document.body.appendChild(link);
            link.click();
            document.body.removeChild(link);
        }
    }

    async downloadAll() {
        if (!this.designResults) return;

        try {
            const response = await fetch('/api/download-all', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    session_id: this.designResults.session_id
                })
            });

            if (!response.ok) {
                throw new Error('Download failed');
            }

            const blob = await response.blob();
            const url = window.URL.createObjectURL(blob);
            const link = document.createElement('a');
            link.href = url;
            link.download = `aop_design_${Date.now()}.zip`;
            document.body.appendChild(link);
            link.click();
            document.body.removeChild(link);
            window.URL.revokeObjectURL(url);

        } catch (error) {
            console.error('Download error:', error);
            this.showError('Failed to download files. Please try individual downloads.');
        }
    }

    goToStep(stepNumber) {
        // Update step indicator
        document.querySelectorAll('.step').forEach((step, index) => {
            step.classList.remove('active', 'completed');
            if (index + 1 < stepNumber) {
                step.classList.add('completed');
            } else if (index + 1 === stepNumber) {
                step.classList.add('active');
            }
        });

        // Show appropriate section
        document.querySelectorAll('.section').forEach(section => {
            section.classList.remove('active');
        });

        const sections = ['upload-section', 'garment-section', 'preview-section'];
        document.getElementById(sections[stepNumber - 1]).classList.add('active');

        this.currentStep = stepNumber;
    }

    resetToUpload() {
        document.getElementById('upload-area').style.display = 'block';
        document.getElementById('image-preview').style.display = 'none';
        document.getElementById('file-input').value = '';
        this.uploadedImage = null;
    }

    startOver() {
        // Reset all state
        this.uploadedImage = null;
        this.selectedGarment = null;
        this.designResults = null;

        // Reset UI
        this.resetToUpload();
        document.getElementById('customization-panel').style.display = 'none';
        document.getElementById('ai-recommendation').style.display = 'none';
        
        document.querySelectorAll('.garment-card').forEach(card => {
            card.classList.remove('selected');
            card.querySelector('.recommended-badge').style.display = 'none';
            card.style.order = '';
        });

        // Reset sliders
        document.getElementById('scale-slider').value = 100;
        document.getElementById('scale-value').textContent = '100%';
        document.getElementById('saturation-slider').value = 100;
        document.getElementById('saturation-value').textContent = '100%';
        document.getElementById('position-select').value = 'center';
        document.getElementById('orientation-select').value = '0';

        // Go to step 1
        this.goToStep(1);
    }

    showLoading(message) {
        // Could implement a global loading indicator
        console.log('Loading:', message);
    }

    hideLoading() {
        // Could implement hiding global loading indicator
        console.log('Loading complete');
    }

    showError(message) {
        alert(message); // Replace with better error UI
    }
}

// Initialize app when DOM is ready
document.addEventListener('DOMContentLoaded', () => {
    window.aopApp = new AOPDesignApp();
});
