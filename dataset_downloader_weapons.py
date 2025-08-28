import os
import requests
import zipfile
import shutil
from pathlib import Path
import json

class WeaponsDatasetDownloader:
    """
    Automated downloader for weapons detection datasets
    """
    
    def __init__(self, download_dir="weapons_data"):
        self.download_dir = Path(download_dir)
        self.download_dir.mkdir(exist_ok=True)
        
        # Available datasets with direct download links
        self.datasets = {
            "roboflow_weapons": {
                "name": "Roboflow Weapon Detection Dataset",
                "description": "Pre-annotated weapons dataset with YOLO format",
                "url": "https://universe.roboflow.com/roboflow-jvuqo/weapon-detection-3qxnj",
                "format": "YOLO",
                "classes": ["weapon"],
                "images": "3000+",
                "manual_download": True
            },
            "sample_weapons": {
                "name": "Sample Weapons Dataset",
                "description": "Small sample dataset for testing",
                "url": "direct",
                "format": "YOLO", 
                "classes": ["handgun", "knife", "rifle"],
                "images": "50",
                "manual_download": False
            }
        }
    
    def list_available_datasets(self):
        """List all available datasets"""
        print("🎯 AVAILABLE WEAPONS DATASETS:")
        print("=" * 50)
        
        for key, dataset in self.datasets.items():
            print(f"\n📁 {dataset['name']}")
            print(f"   Description: {dataset['description']}")
            print(f"   Format: {dataset['format']}")
            print(f"   Classes: {', '.join(dataset['classes'])}")
            print(f"   Images: {dataset['images']}")
            print(f"   Auto Download: {'❌' if dataset['manual_download'] else '✅'}")
            if dataset['manual_download']:
                print(f"   Manual URL: {dataset['url']}")
    
    def download_roboflow_instructions(self):
        """Provide instructions for downloading Roboflow datasets"""
        instructions = """
🚀 ROBOFLOW DATASET DOWNLOAD INSTRUCTIONS
========================================

STEP 1: Visit Roboflow Universe
-------------------------------
Go to: https://universe.roboflow.com/

STEP 2: Search for Weapon Datasets
----------------------------------
Search for: "weapon detection" or use these direct links:

1. Main Weapon Detection Dataset:
   https://universe.roboflow.com/roboflow-jvuqo/weapon-detection-3qxnj

2. Gun Detection Dataset:
   https://universe.roboflow.com/brad-dwyer/gun-detection-olsj1

3. Knife Detection Dataset:
   https://universe.roboflow.com/knife-detection/knife-detection-fyam5

STEP 3: Download Dataset
------------------------
1. Click on your chosen dataset
2. Click "Download Dataset" button
3. Select format: "YOLOv8"
4. Choose split: Train/Valid/Test (70/20/10 recommended)
5. Click "Continue"
6. Download the ZIP file

STEP 4: Extract and Setup
-------------------------
1. Extract the ZIP file to your project directory
2. Rename the folder to "weapons_dataset"
3. The structure should look like:
   weapons_dataset/
   ├── train/
   │   ├── images/
   │   └── labels/
   ├── valid/
   │   ├── images/
   │   └── labels/
   ├── test/
   │   ├── images/
   │   └── labels/
   └── data.yaml

STEP 5: Verify Dataset
----------------------
Run the validation script to check your dataset:
python weapons_dataset.py

🔑 PRO TIPS:
============
- Create a free Roboflow account for faster downloads
- Choose datasets with 1000+ images for better accuracy
- Prefer datasets with multiple weapon types
- Check the annotation quality in the preview
- Download in YOLOv8 format to avoid conversion issues

📊 RECOMMENDED DATASETS BY USE CASE:
===================================

For General Weapons Detection:
- Roboflow Weapon Detection (3qxnj) - Best overall
- 3000+ images, multiple weapon types

For Firearm-Specific Detection:
- Gun Detection (olsj1) - Focused on firearms
- High quality handgun/rifle annotations

For Knife Detection:
- Knife Detection (fyam5) - Specialized for bladed weapons
- Various knife types and scenarios

For Custom Training:
- Weapon Classification (s7kdl) - Good for fine-tuning
- Clean annotations, balanced classes
        """
        
        instructions_file = self.download_dir / "ROBOFLOW_DOWNLOAD_INSTRUCTIONS.txt"
        with open(instructions_file, 'w', encoding='utf-8') as f:
            f.write(instructions)
        
        print(f"📄 Instructions saved to: {instructions_file}")
        print(instructions)
    
    def download_kaggle_instructions(self):
        """Provide instructions for downloading Kaggle datasets"""
        instructions = """
📊 KAGGLE DATASET DOWNLOAD INSTRUCTIONS
======================================

STEP 1: Setup Kaggle API
-------------------------
1. Create account at: https://www.kaggle.com/
2. Go to Account settings: https://www.kaggle.com/account
3. Scroll to "API" section
4. Click "Create New API Token"
5. Download kaggle.json file

STEP 2: Install Kaggle API
---------------------------
pip install kaggle

STEP 3: Configure API Key
-------------------------
# Windows:
mkdir %USERPROFILE%\\.kaggle
copy kaggle.json %USERPROFILE%\\.kaggle\\
# Make sure file is private

STEP 4: Download Weapons Datasets
----------------------------------

# Main Weapons Detection Dataset (8000+ images)
kaggle datasets download -d issaisasank/weapons-detection-dataset

# Gun Detection Dataset
kaggle datasets download -d debashish311601/gun-detection-dataset

# Knife Detection Dataset
kaggle datasets download -d sshikamaru/knife-detection-image-dataset

# Weapon Classification Dataset
kaggle datasets download -d gpiosenka/weapon-image-classification

# Pistol Detection Dataset
kaggle datasets download -d atulyakumar98/pistol-detection

STEP 5: Extract and Convert
---------------------------
# Extract files
unzip weapons-detection-dataset.zip -d weapons_data/

# Convert to YOLO format if needed
# (Most Kaggle datasets need format conversion)

🔧 FORMAT CONVERSION:
====================
Many Kaggle datasets come in different formats. You may need to convert:

From PASCAL VOC to YOLO:
- Use tools like roboflow or custom scripts
- Convert XML annotations to YOLO format

From COCO to YOLO:
- Use ultralytics conversion tools
- JSON to TXT format conversion

📊 TOP KAGGLE WEAPONS DATASETS:
==============================

1. issaisasank/weapons-detection-dataset
   - 8000+ images
   - Multiple weapon types
   - Good for general detection

2. debashish311601/gun-detection-dataset
   - Focused on firearms
   - Real-world scenarios
   - High quality images

3. gpiosenka/weapon-image-classification
   - Clean classification dataset
   - Good for transfer learning
   - Balanced classes

4. sshikamaru/knife-detection-image-dataset
   - Specialized for knives
   - Various blade types
   - Good annotation quality
        """
        
        instructions_file = self.download_dir / "KAGGLE_DOWNLOAD_INSTRUCTIONS.txt"
        with open(instructions_file, 'w', encoding='utf-8') as f:
            f.write(instructions)
        
        print(f"📄 Instructions saved to: {instructions_file}")
        print(instructions)
    
    def create_sample_dataset(self):
        """Create a small sample dataset for testing"""
        print("Creating sample weapons dataset...")
        
        # Create directory structure
        sample_dir = self.download_dir / "sample_weapons"
        for split in ['train', 'valid', 'test']:
            (sample_dir / split / 'images').mkdir(parents=True, exist_ok=True)
            (sample_dir / split / 'labels').mkdir(parents=True, exist_ok=True)
        
        # Create sample YAML config
        config = {
            'path': str(sample_dir.absolute()),
            'train': 'train/images',
            'val': 'valid/images', 
            'test': 'test/images',
            'nc': 10,
            'names': ['handgun', 'knife', 'rifle', 'sword', 'bat', 
                     'hammer', 'axe', 'chainsaw', 'scissors', 'grenade']
        }
        
        import yaml
        with open(sample_dir / 'data.yaml', 'w') as f:
            yaml.dump(config, f)
        
        # Create sample annotation files
        sample_annotations = [
            "0 0.5 0.3 0.2 0.4",  # handgun
            "1 0.7 0.6 0.15 0.25",  # knife
            "2 0.2 0.4 0.3 0.5"   # rifle
        ]
        
        for split in ['train', 'valid']:
            for i, annotation in enumerate(sample_annotations):
                label_file = sample_dir / split / 'labels' / f'sample_{i}.txt'
                with open(label_file, 'w') as f:
                    f.write(annotation)
                
                # Create placeholder for image file
                img_file = sample_dir / split / 'images' / f'sample_{i}.jpg'
                with open(img_file, 'w') as f:
                    f.write("# Placeholder - replace with actual weapon images")
        
        print(f"✅ Sample dataset created at: {sample_dir}")
        print("⚠️  Replace placeholder files with actual weapon images!")
        
        return sample_dir
    
    def download_open_images_weapons(self):
        """Instructions for downloading Open Images weapons subset"""
        instructions = """
🌐 OPEN IMAGES DATASET DOWNLOAD
===============================

STEP 1: Install FiftyOne
-------------------------
pip install fiftyone

STEP 2: Download Weapons Subset
-------------------------------
import fiftyone as fo
import fiftyone.zoo as foz

# Download Open Images subset with weapon classes
dataset = foz.load_zoo_dataset(
    "open-images-v7",
    split="train",
    label_types=["detections"],
    classes=["Weapon", "Handgun", "Rifle", "Sword", "Knife"],
    max_samples=5000,
    dataset_name="weapons_openimages"
)

STEP 3: Export to YOLO Format
-----------------------------
# Export dataset in YOLO format
dataset.export(
    export_dir="weapons_openimages_yolo",
    dataset_type=fo.types.YOLOv5Dataset,
    label_field="detections"
)

📊 AVAILABLE WEAPON CLASSES:
============================
- Weapon (general)
- Handgun
- Rifle  
- Sword
- Knife

💡 ADVANTAGES:
==============
- High quality annotations
- Large scale dataset
- Official Google dataset
- Regular updates
- Multiple scenarios

⚠️ CONSIDERATIONS:
==================ю

- Large download size
- Requires good internet connection
- May need format conversion
- Some classes may be sparse
        """
        
        instructions_file = self.download_dir / "OPEN_IMAGES_INSTRUCTIONS.txt"
        with open(instructions_file, 'w', encoding='utf-8') as f:
            f.write(instructions)
        
        print(f"📄 Instructions saved to: {instructions_file}")
        print(instructions)
    
    def show_quick_start_menu(self):
        """Show interactive menu for dataset download"""
        print("\n🎯 WEAPONS DATASET DOWNLOADER")
        print("=" * 40)
        print("1. 📊 List Available Datasets")
        print("2. 🚀 Roboflow Download Instructions") 
        print("3. 📈 Kaggle Download Instructions")
        print("4. 🌐 Open Images Instructions")
        print("5. 🧪 Create Sample Dataset")
        print("6. ❌ Exit")
        
        while True:
            choice = input("\nSelect option (1-6): ").strip()
            
            if choice == '1':
                self.list_available_datasets()
            elif choice == '2':
                self.download_roboflow_instructions()
            elif choice == '3':
                self.download_kaggle_instructions()
            elif choice == '4':
                self.download_open_images_weapons()
            elif choice == '5':
                self.create_sample_dataset()
            elif choice == '6':
                print("👋 Goodbye!")
                break
            else:
                print("❌ Invalid choice. Please select 1-6.")

if __name__ == "__main__":
    downloader = WeaponsDatasetDownloader()
    downloader.show_quick_start_menu()
