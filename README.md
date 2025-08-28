# 🛡️ Enhanced Threat Detection System

[![Python](https://img.shields.io/badge/Python-3.8%2B-blue.svg)](https://www.python.org/downloads/)
[![YOLOv8](https://img.shields.io/badge/YOLOv8-Ultralytics-orange.svg)](https://github.com/ultralytics/ultralytics)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Accuracy](https://img.shields.io/badge/mAP50-84.8%25-brightgreen.svg)](#performance-metrics)

A state-of-the-art AI-powered threat detection system designed for real-time identification of firearms and weapons using computer vision. Built with YOLOv8 and optimized for CPU inference, this system provides comprehensive threat assessment capabilities for security applications.

![Threat Detection Demo](gun_detection_test_1.jpg)

## 🚀 Key Features

### 🎯 Detection Capabilities
- **Real-time Camera Monitoring**: Live threat detection through webcam or IP cameras
- **Video File Analysis**: Comprehensive analysis of pre-recorded security footage
- **Single Image Processing**: Instant threat assessment for static images
- **Multi-format Support**: Compatible with MP4, AVI, MOV, JPG, PNG formats

### 🤖 AI Performance
- **Custom-trained Model**: Specialized YOLOv8 model for firearm identification
- **High Accuracy**: 84.8% mAP50, 84.6% Recall, 77.6% Precision
- **Fast Inference**: 30-60ms processing time per frame
- **Lightweight**: 5.9MB model size for efficient deployment
- **CPU Optimized**: No GPU required, runs on standard hardware

### 📊 Advanced Analytics
- **Threat Level Assessment**: Intelligent scoring system (0-100% threat level)
- **Comprehensive Reports**: Detailed session analysis with statistics
- **Critical Incident Logging**: Automatic documentation of high-threat events
- **Performance Monitoring**: Real-time FPS and detection rate tracking
- **Export Capabilities**: JSON logs, annotated videos, screenshots

### 🔧 Technical Features
- **Cross-platform**: Windows, Linux, macOS compatible
- **Modular Design**: Easy to extend and customize
- **Professional Interface**: Interactive menu system with multiple detection modes
- **Batch Processing**: Efficient handling of large video files

## 📁 Project Structure

```
enhanced-threat-detection/
├── 📄 README.md                          # This file
├── 🔧 enhanced_threat_detector.py       # Main detection system (Entry Point)
├── 🎓 train_guns_optimized.py           # Model training script
├── 📥 dataset_downloader_weapons.py     # Dataset acquisition utility
├── 🤖 guns_detector_cpu_optimized.pt    # Pre-trained model (5.9MB)
├── 📋 requirements.txt                   # Python dependencies
├── 📝 LICENSE                           # MIT License
├── 🤝 CONTRIBUTING.md                   # Contribution guidelines
├── 🙈 .gitignore                        # Git ignore rules
├── 📖 ENHANCED_THREAT_DETECTOR_FEATURES.md # Detailed feature documentation
├── 🖼️ gun_detection_test_1.jpg          # Demo image - Handgun detection
├── 🖼️ gun_detection_test_2.jpg          # Demo image - Multiple weapons
├── 🖼️ gun_detection_test_3.jpg          # Demo image - Low light conditions
└── 📚 datasets/                         # Training datasets directory
    ├── guns-object-detection/           # Original gun dataset (333 images)
    └── guns_yolo_format/               # YOLO formatted training data
```

## 🛠️ Installation & Setup

### Prerequisites
- **Python**: 3.8 or higher (Recommended: Python 3.9+)
- **Memory**: 4GB RAM minimum (8GB recommended)
- **Storage**: 2GB free disk space
- **Camera**: USB webcam or IP camera (for real-time detection)
- **OS**: Windows 10+, Ubuntu 18.04+, macOS 10.14+

### Step 1: Clone the Repository
```bash
git clone https://github.com/yourusername/enhanced-threat-detection.git
cd enhanced-threat-detection
```

### Step 2: Create Virtual Environment
```bash
# Create virtual environment
python -m venv .venv

# Activate virtual environment
# On Windows:
.venv\Scripts\activate

# On Linux/macOS:
source .venv/bin/activate
```

### Step 3: Install Dependencies
```bash
# Upgrade pip to latest version
pip install --upgrade pip

# Install required packages
pip install -r requirements.txt
```

### Step 4: Verify Installation
```bash
# Test the installation
python -c "import torch; import cv2; import ultralytics; print('✅ Installation successful!')"
```

## 🚀 Quick Start Guide

### Option 1: Real-time Camera Detection
```bash
python enhanced_threat_detector.py
# Select: 1. 📷 Real-time camera detection
# Follow the prompts to configure camera settings
```

### Option 2: Video File Analysis
```bash
python enhanced_threat_detector.py
# Select: 2. 🎬 Video file detection
# Enter the path to your video file
# Configure output options (save video/logs)
```

### Option 3: Single Image Analysis
```bash
python enhanced_threat_detector.py
# Select: 3. 🖼️ Single image detection
# Enter the path to your image file
# View results and save annotated image
```

### Option 4: Model Information
```bash
python enhanced_threat_detector.py
# Select: 4. ℹ️ Model information
# View detailed model specifications and performance metrics
```

## 📊 Usage Examples

### Example 1: Security Camera Monitoring
```python
from enhanced_threat_detector import ThreatDetector

# Initialize the threat detection system
detector = ThreatDetector()

# Start real-time monitoring with logging
detector.run_camera_detection(camera_id=0, save_detections=True)
```

### Example 2: Analyze Security Footage
```python
# Process a security video file
detector.run_video_detection(
    video_path="security_footage.mp4",
    save_output=True,      # Save annotated video
    save_detections=True   # Save detection logs
)
```

### Example 3: Batch Image Processing
```python
import cv2

# Process multiple images
for image_path in ["image1.jpg", "image2.jpg", "image3.jpg"]:
    image = cv2.imread(image_path)
    annotated_image, detections, threat_level = detector.detect_threats(image)
    print(f"{image_path}: {len(detections)} threats detected, max threat: {threat_level}%")
```

## 📋 Sample Output

### Threat Detection Summary
```
📊 THREAT DETECTION SUMMARY
==================================================
🕐 Session Duration: 45.2 seconds
📹 Total Frames Processed: 1,356
⚠️ Frames with Detections: 23
🎯 Total Objects Detected: 31
📊 Average Threat Level: 67.3%
🚨 Maximum Threat Level: 95%

🔥 THREAT LEVEL BREAKDOWN:
   🔴 High Threat (≥80%): 18 frames
   🟠 Medium Threat (50-79%): 3 frames
   🟡 Low Threat (20-49%): 2 frames

🎯 DETECTED OBJECTS:
   gun: 28 detections (Avg: 94.2%, Max: 95%)
   knife: 3 detections (Avg: 83.7%, Max: 85%)

🚨 CRITICAL INCIDENTS (≥80% Threat):
   14:30:15 - Threat: 95% - Objects: gun
   14:30:18 - Threat: 95% - Objects: gun
   14:30:22 - Threat: 85% - Objects: knife

💡 RECOMMENDATIONS:
   🚨 IMMEDIATE ACTION REQUIRED - Very high threat detected

⚡ PERFORMANCE STATS:
   Average FPS: 30.0
   Detection Rate: 1.7% of frames
==================================================
```

## 🔄 Model Training

### Training on Custom Dataset
```bash
# Train with your own dataset
python train_guns_optimized.py

# The script will automatically:
# 1. Analyze your system specifications
# 2. Optimize training parameters for CPU
# 3. Convert dataset formats if needed
# 4. Train the model with progress monitoring
# 5. Save the trained model
```

### Training Features
- **Automatic Format Conversion**: Supports YOLO, Pascal VOC, COCO formats
- **CPU Optimization**: Intelligent parameter tuning for CPU training
- **Progress Monitoring**: Real-time training metrics and validation scores
- **Early Stopping**: Prevents overfitting with intelligent stopping criteria
- **System Analysis**: Automatically detects and optimizes for your hardware

### Dataset Requirements
- **Images**: JPG, PNG, or other common formats
- **Annotations**: YOLO txt files, XML files, or JSON annotations
- **Minimum Size**: 100+ images recommended (current model trained on 333 images)
- **Directory Structure**:
  ```
  your_dataset/
  ├── images/
  │   ├── train/
  │   ├── val/
  │   └── test/
  └── labels/
      ├── train/
      ├── val/
      └── test/
  ```

## 🎛️ Configuration & Customization

### Threat Level Customization
Edit threat levels in `enhanced_threat_detector.py`:
```python
self.threat_levels = {
    'gun': 95,          # Firearms - Critical threat
    'knife': 85,        # Bladed weapons - High threat
    'rifle': 98,        # Rifles - Maximum threat
    'pistol': 95,       # Handguns - Critical threat
    'scissors': 40,     # Potential weapons - Medium threat
    'unknown': 10       # Default - Very low threat
}
```

### Detection Parameters
```python
# Adjust model confidence and IoU thresholds
self.model.conf = 0.3   # Confidence threshold (0-1)
self.model.iou = 0.5    # IoU threshold for Non-Maximum Suppression
```

### Camera Settings
```python
# Customize camera properties
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)   # Frame width
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)  # Frame height
cap.set(cv2.CAP_PROP_FPS, 30)            # Frames per second
```

## 📈 Performance Metrics

### Model Performance
| Metric | Value | Description |
|--------|-------|-------------|
| **mAP50** | 84.8% | Mean Average Precision at IoU=0.5 |
| **Recall** | 84.6% | Percentage of actual threats detected |
| **Precision** | 77.6% | Percentage of detections that are correct |
| **Model Size** | 5.9MB | Compact model for efficient deployment |
| **Inference Speed** | 30-60ms | Processing time per frame (CPU) |
| **Training Time** | 41 minutes | On Intel i7-1255U processor |

### System Requirements
| Component | Minimum | Recommended |
|-----------|---------|-------------|
| **CPU** | Intel i5 / AMD Ryzen 5 | Intel i7 / AMD Ryzen 7 |
| **RAM** | 4GB | 8GB+ |
| **Storage** | 2GB free space | 5GB+ free space |
| **Camera** | 720p USB webcam | 1080p camera |
| **OS** | Windows 10, Ubuntu 18.04, macOS 10.14 | Latest versions |

## 📋 Dependencies

### Core Libraries
```txt
ultralytics>=8.0.0      # YOLOv8 framework
opencv-python>=4.8.0    # Computer vision operations
torch>=2.0.0            # Deep learning framework
numpy>=1.24.0           # Numerical computing
Pillow>=9.5.0           # Image processing
PyYAML>=6.0             # Configuration file handling
psutil>=5.9.0           # System and process monitoring
```

### Optional Dependencies
```txt
# For GPU acceleration (optional)
torch-gpu>=2.0.0

# For advanced image processing
scikit-image>=0.19.0

# For data analysis
pandas>=1.5.0
matplotlib>=3.6.0
```

## 🔒 Security & Ethical Considerations

### ⚠️ Important Security Notes
- **Professional Use Only**: Designed for legitimate security applications
- **Human Oversight Required**: Never use as sole basis for security decisions
- **Privacy Compliance**: Ensure compliance with local privacy laws
- **Ethical Deployment**: Use responsibly and transparently

### ✅ Recommended Use Cases
- Security checkpoint monitoring and screening
- Building access control and perimeter security
- Event security enhancement and crowd monitoring
- Training simulations and educational purposes
- Research and development in security technology

### ❌ Not Recommended For
- Standalone automated decision-making systems
- Unsupervised law enforcement applications
- Privacy-invasive surveillance without consent
- Any application without human oversight

### 🛡️ Best Practices
1. **Always combine with human judgment**
2. **Implement proper access controls**
3. **Maintain audit logs of system usage**
4. **Regular system accuracy validation**
5. **Clear privacy policies and user consent**
6. **Staff training on system limitations**

## 🐛 Troubleshooting

### Common Issues & Solutions

#### Camera Not Detected
```bash
# Check camera permissions and availability
python -c "import cv2; cap = cv2.VideoCapture(0); print('Camera available:', cap.isOpened())"

# Try different camera IDs
python enhanced_threat_detector.py
# Select camera detection and try camera IDs: 0, 1, 2
```

#### Low Detection Accuracy
- Ensure good lighting conditions
- Check camera focus and positioning
- Verify objects are clearly visible
- Adjust confidence threshold if needed

#### Performance Issues
```python
# Reduce image resolution for faster processing
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 320)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 240)

# Lower detection confidence for fewer false positives
self.model.conf = 0.5
```

#### Import Errors
```bash
# Reinstall dependencies
pip uninstall torch torchvision opencv-python ultralytics
pip install -r requirements.txt

# Check Python version compatibility
python --version  # Should be 3.8+
```

#### Memory Issues
- Close other applications to free RAM
- Reduce batch size in training configuration
- Process smaller video segments
- Use lower resolution inputs

## 🤝 Contributing

We welcome contributions from the community! Please see our [CONTRIBUTING.md](CONTRIBUTING.md) file for detailed guidelines.

### Quick Contribution Guide
1. **Fork** the repository
2. **Create** a feature branch (`git checkout -b feature/amazing-feature`)
3. **Commit** your changes (`git commit -m 'Add amazing feature'`)
4. **Push** to the branch (`git push origin feature/amazing-feature`)
5. **Open** a Pull Request

### Areas for Contribution
- 🐛 Bug fixes and improvements
- ✨ New detection features
- 📚 Documentation enhancements
- 🚀 Performance optimizations
- 🧪 Testing and validation
- 🌍 Internationalization

## 📄 License

This project is licensed under the MIT License with additional security and ethical use clauses. See the [LICENSE](LICENSE) file for complete details.

### License Summary
- ✅ Commercial and personal use permitted
- ✅ Modification and distribution allowed
- ✅ Private use encouraged
- ⚠️ Must include license and copyright notice
- ⚠️ Must comply with security and ethical guidelines

## 🔄 Changelog & Roadmap

### Recent Updates (v2.0)
- ✅ Enhanced video processing with progress tracking
- ✅ Comprehensive threat analysis and reporting
- ✅ CPU optimization improvements
- ✅ Multi-format video support
- ✅ Professional documentation

### Upcoming Features (v2.1)
- 🔄 Multi-camera simultaneous monitoring
- 🔄 Cloud deployment options and APIs
- 🔄 Mobile app integration
- 🔄 Advanced analytics dashboard
- 🔄 Real-time alert notification system

### Long-term Roadmap
- 🔮 Integration with security management systems
- 🔮 Edge device deployment capabilities
- 🔮 Advanced threat prediction algorithms
- 🔮 Multi-language user interface
- 🔮 Custom training web interface

## 🆘 Support & Community

### Getting Help
- 📚 **Documentation**: Check [ENHANCED_THREAT_DETECTOR_FEATURES.md](ENHANCED_THREAT_DETECTOR_FEATURES.md)
- 🐛 **Bug Reports**: [GitHub Issues](https://github.com/yourusername/enhanced-threat-detection/issues)
- 💬 **Discussions**: [GitHub Discussions](https://github.com/yourusername/enhanced-threat-detection/discussions)
- 📧 **Contact**: [your-email@example.com]

### Community Guidelines
- Be respectful and inclusive
- Help others learn and contribute
- Follow our code of conduct
- Share knowledge and experiences

## 📞 Contact Information

- **GitHub**: [@yourusername](https://github.com/yourusername)
- **Email**: [your-email@example.com]
- **LinkedIn**: [Your LinkedIn Profile]
- **Project Homepage**: [Project Website]

## 🙏 Acknowledgments

- **Ultralytics Team** for the excellent YOLOv8 framework
- **OpenCV Community** for computer vision tools
- **PyTorch Team** for the deep learning framework
- **Contributors** who helped improve this project
- **Security Researchers** who provided feedback and guidance

---

## 📊 Repository Statistics

![GitHub stars](https://img.shields.io/github/stars/yourusername/enhanced-threat-detection)
![GitHub forks](https://img.shields.io/github/forks/yourusername/enhanced-threat-detection)
![GitHub issues](https://img.shields.io/github/issues/yourusername/enhanced-threat-detection)
![GitHub pull requests](https://img.shields.io/github/issues-pr/yourusername/enhanced-threat-detection)

**⚠️ Disclaimer**: This software is provided for educational and legitimate security purposes only. Users are responsible for ensuring compliance with applicable laws and regulations. The authors assume no liability for misuse of this software.

**🛡️ Security Notice**: This system is designed to assist human security professionals and should never be used as the sole basis for security decisions. Always combine automated detection with human oversight and judgment.
