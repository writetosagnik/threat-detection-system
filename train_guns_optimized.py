import os
import sys
import shutil
import random
from pathlib import Path
import cv2
import torch
from ultralytics import YOLO
import yaml
import numpy as np
from PIL import Image

# Force CPU usage for optimization
os.environ['CUDA_VISIBLE_DEVICES'] = ''
os.environ['PYTORCH_CUDA_ALLOC_CONF'] = 'max_split_size_mb:32'

class GunsDatasetTrainer:
    """
    Optimized trainer for guns-object-detection dataset with CPU optimization
    """
    
    def __init__(self, dataset_path="datasets/guns-object-detection"):
        self.dataset_path = Path(dataset_path)
        self.processed_path = Path("datasets/guns_yolo_format")
        self.model = None
        
        # CPU optimization settings
        self.cpu_optimized_params = {
            'batch_size': 4,  # Very small batch for CPU
            'workers': 2,     # Limited workers for CPU
            'img_size': 416,  # Smaller image size for faster processing
            'epochs': 50,     # Reduced epochs for faster training
            'patience': 15,   # Early stopping
            'lr0': 0.001,     # Lower learning rate for CPU
        }
        
        print(f"🎯 Guns Dataset Trainer initialized")
        print(f"   Dataset path: {self.dataset_path}")
        print(f"   Processed path: {self.processed_path}")
        print(f"   CPU optimized: {not torch.cuda.is_available()}")
    
    def analyze_dataset(self):
        """Analyze the original dataset structure"""
        images_dir = self.dataset_path / "Images"
        labels_dir = self.dataset_path / "Labels"
        
        images = list(images_dir.glob("*.jpeg"))
        labels = list(labels_dir.glob("*.txt"))
        
        print(f"📊 Dataset Analysis:")
        print(f"   Images found: {len(images)}")
        print(f"   Labels found: {len(labels)}")
        
        # Analyze first few labels to understand format
        if labels:
            sample_label = labels[0]
            with open(sample_label, 'r') as f:
                content = f.read().strip().split('\n')
            print(f"   Sample label format: {content}")
        
        return len(images), len(labels)
    
    def convert_to_yolo_format(self):
        """Convert the custom format to YOLO format"""
        print("🔄 Converting dataset to YOLO format...")
        
        images_dir = self.dataset_path / "Images"
        labels_dir = self.dataset_path / "Labels"
        
        # Create YOLO format directory structure
        yolo_dirs = [
            self.processed_path / "images" / "train",
            self.processed_path / "images" / "val", 
            self.processed_path / "images" / "test",
            self.processed_path / "labels" / "train",
            self.processed_path / "labels" / "val",
            self.processed_path / "labels" / "test"
        ]
        
        for dir_path in yolo_dirs:
            dir_path.mkdir(parents=True, exist_ok=True)
        
        # Get all image files
        image_files = list(images_dir.glob("*.jpeg"))
        total_images = len(image_files)
        
        # Split dataset: 70% train, 20% val, 10% test
        random.shuffle(image_files)
        train_split = int(0.7 * total_images)
        val_split = int(0.9 * total_images)
        
        train_images = image_files[:train_split]
        val_images = image_files[train_split:val_split]
        test_images = image_files[val_split:]
        
        print(f"   Train images: {len(train_images)}")
        print(f"   Val images: {len(val_images)}")
        print(f"   Test images: {len(test_images)}")
        
        # Convert and copy files
        for split, images in [("train", train_images), ("val", val_images), ("test", test_images)]:
            for img_file in images:
                img_name = img_file.stem
                
                # Copy image
                dst_img = self.processed_path / "images" / split / f"{img_name}.jpeg"
                shutil.copy2(img_file, dst_img)
                
                # Convert label
                label_file = labels_dir / f"{img_name}.txt"
                if label_file.exists():
                    self.convert_label_file(label_file, img_file, split)
        
        print("✅ Dataset conversion completed!")
        return self.create_yaml_config()
    
    def convert_label_file(self, label_file, img_file, split):
        """Convert single label file from custom format to YOLO format"""
        try:
            # Read original image to get dimensions
            img = cv2.imread(str(img_file))
            img_height, img_width = img.shape[:2]
            
            # Read label file
            with open(label_file, 'r') as f:
                lines = f.read().strip().split('\n')
            
            if not lines or lines[0] == '':
                return
            
            num_objects = int(lines[0])
            yolo_annotations = []
            
            # Convert each bounding box
            for i in range(1, min(num_objects + 1, len(lines))):
                coords = lines[i].strip().split()
                if len(coords) >= 4:
                    # Original format appears to be: x1 y1 x2 y2 (absolute coordinates)
                    x1, y1, x2, y2 = map(int, coords[:4])
                    
                    # Convert to YOLO format (normalized center x, center y, width, height)
                    center_x = (x1 + x2) / 2.0 / img_width
                    center_y = (y1 + y2) / 2.0 / img_height
                    width = (x2 - x1) / img_width
                    height = (y2 - y1) / img_height
                    
                    # Ensure values are within [0, 1]
                    center_x = max(0, min(1, center_x))
                    center_y = max(0, min(1, center_y))
                    width = max(0, min(1, width))
                    height = max(0, min(1, height))
                    
                    # Class 0 for gun (single class)
                    yolo_annotations.append(f"0 {center_x:.6f} {center_y:.6f} {width:.6f} {height:.6f}")
            
            # Save YOLO format label
            label_name = label_file.stem
            yolo_label_file = self.processed_path / "labels" / split / f"{label_name}.txt"
            with open(yolo_label_file, 'w') as f:
                f.write('\n'.join(yolo_annotations))
                
        except Exception as e:
            print(f"❌ Error converting label {label_file}: {e}")
    
    def create_yaml_config(self):
        """Create YOLO dataset configuration file"""
        config = {
            'path': str(self.processed_path.absolute()),
            'train': 'images/train',
            'val': 'images/val',
            'test': 'images/test',
            'nc': 1,  # Number of classes (guns only)
            'names': ['gun']  # Class names
        }
        
        yaml_path = self.processed_path / 'dataset.yaml'
        with open(yaml_path, 'w') as f:
            yaml.dump(config, f, default_flow_style=False)
        
        print(f"📄 Created YOLO config: {yaml_path}")
        return yaml_path
    
    def get_system_specs(self):
        """Get system specifications for optimization"""
        import psutil
        
        specs = {
            'cpu_count': psutil.cpu_count(),
            'cpu_count_logical': psutil.cpu_count(logical=True),
            'memory_gb': round(psutil.virtual_memory().total / (1024**3), 2),
            'cuda_available': torch.cuda.is_available()
        }
        
        print(f"💻 System Specifications:")
        print(f"   CPU cores: {specs['cpu_count']} physical, {specs['cpu_count_logical']} logical")
        print(f"   RAM: {specs['memory_gb']} GB")
        print(f"   CUDA: {'✅' if specs['cuda_available'] else '❌'}")
        
        # Optimize parameters based on system specs
        if specs['memory_gb'] < 8:
            self.cpu_optimized_params['batch_size'] = 2
            self.cpu_optimized_params['img_size'] = 320
        elif specs['memory_gb'] >= 16:
            self.cpu_optimized_params['batch_size'] = 8
            self.cpu_optimized_params['img_size'] = 640
        
        if specs['cpu_count'] >= 8:
            self.cpu_optimized_params['workers'] = 4
        
        print(f"⚙️ Optimized Parameters:")
        for key, value in self.cpu_optimized_params.items():
            print(f"   {key}: {value}")
        
        return specs
    
    def train_model(self, yaml_path):
        """Train the YOLOv8 model with CPU optimization"""
        print(f"🚀 Starting optimized training...")
        
        try:
            # Load YOLOv8 nano model (smallest/fastest)
            self.model = YOLO('yolov8n.pt')
            
            # Training parameters optimized for CPU
            training_args = {
                'data': str(yaml_path),
                'epochs': self.cpu_optimized_params['epochs'],
                'imgsz': self.cpu_optimized_params['img_size'],
                'batch': self.cpu_optimized_params['batch_size'],
                'workers': self.cpu_optimized_params['workers'],
                'device': 'cpu',
                'patience': self.cpu_optimized_params['patience'],
                'save_period': 10,  # Save checkpoint every 10 epochs
                'val': True,
                'plots': True,
                'verbose': True,
                'project': 'guns_training',
                'name': 'guns_yolov8_cpu',
                'exist_ok': True,
                'lr0': self.cpu_optimized_params['lr0'],
                'weight_decay': 0.0005,
                'warmup_epochs': 3,
                'warmup_momentum': 0.8,
                'box': 7.5,  # Box loss gain
                'cls': 0.5,  # Class loss gain  
                'dfl': 1.5,  # DFL loss gain
                'mosaic': 0.5,  # Mosaic augmentation probability
                'copy_paste': 0.0,  # Disable copy-paste for CPU
                'auto_augment': None,  # Disable auto augmentation for CPU
                'erasing': 0.0,  # Disable random erasing for CPU
            }
            
            print(f"📋 Training Configuration:")
            for key, value in training_args.items():
                print(f"   {key}: {value}")
            
            # Start training
            results = self.model.train(**training_args)
            
            print("✅ Training completed successfully!")
            
            # Save the final model
            model_path = 'guns_detector_cpu_optimized.pt'
            self.model.save(model_path)
            print(f"💾 Model saved as: {model_path}")
            
            return model_path, results
            
        except Exception as e:
            print(f"❌ Training error: {e}")
            return None, None
    
    def evaluate_model(self, model_path=None):
        """Evaluate the trained model"""
        if model_path and os.path.exists(model_path):
            model = YOLO(model_path)
        elif self.model:
            model = self.model
        else:
            print("❌ No model available for evaluation")
            return
        
        try:
            print("📊 Evaluating model...")
            
            # Run validation
            results = model.val(
                data=str(self.processed_path / 'dataset.yaml'),
                device='cpu',
                batch=self.cpu_optimized_params['batch_size'],
                imgsz=self.cpu_optimized_params['img_size']
            )
            
            print(f"📈 Evaluation Results:")
            print(f"   mAP50: {results.box.map50:.3f}")
            print(f"   mAP50-95: {results.box.map:.3f}")
            print(f"   Precision: {results.box.mp:.3f}")
            print(f"   Recall: {results.box.mr:.3f}")
            
            return results
            
        except Exception as e:
            print(f"❌ Evaluation error: {e}")
            return None
    
    def test_detection(self, model_path=None):
        """Test the model on sample images"""
        if model_path and os.path.exists(model_path):
            model = YOLO(model_path)
        elif self.model:
            model = self.model
        else:
            print("❌ No model available for testing")
            return
        
        # Find test images
        test_dir = self.processed_path / "images" / "test"
        test_images = list(test_dir.glob("*.jpeg"))
        
        if not test_images:
            print("❌ No test images found")
            return
        
        print(f"🔍 Testing on {len(test_images)} images...")
        
        # Test on first few images
        for i, img_path in enumerate(test_images[:3]):
            try:
                print(f"\n   Testing image {i+1}: {img_path.name}")
                
                # Run inference
                results = model(str(img_path), device='cpu', conf=0.25)
                
                # Process results
                for r in results:
                    boxes = r.boxes
                    if boxes is not None and len(boxes) > 0:
                        print(f"     🎯 Detected {len(boxes)} guns:")
                        for j, box in enumerate(boxes):
                            confidence = float(box.conf[0])
                            print(f"       Gun {j+1}: {confidence:.2f} confidence (Threat: 95%)")
                    else:
                        print(f"     ❌ No guns detected")
                
                # Save annotated result
                result_path = f"gun_detection_test_{i+1}.jpg"
                results[0].save(filename=result_path)
                print(f"     💾 Result saved: {result_path}")
                
            except Exception as e:
                print(f"     ❌ Error testing {img_path.name}: {e}")

def main():
    """Main training function"""
    print("🎯 GUNS DETECTION TRAINER - CPU OPTIMIZED")
    print("=" * 50)
    
    # Initialize trainer
    trainer = GunsDatasetTrainer()
    
    # Analyze original dataset
    img_count, label_count = trainer.analyze_dataset()
    
    if img_count == 0:
        print("❌ No images found in dataset!")
        return
    
    # Get system specifications
    trainer.get_system_specs()
    
    # Convert dataset to YOLO format
    yaml_path = trainer.convert_to_yolo_format()
    
    # Confirm training parameters
    print(f"\n⚙️ Ready to train with CPU optimization:")
    print(f"   Images: {img_count}")
    print(f"   Batch size: {trainer.cpu_optimized_params['batch_size']}")
    print(f"   Image size: {trainer.cpu_optimized_params['img_size']}")
    print(f"   Epochs: {trainer.cpu_optimized_params['epochs']}")
    
    proceed = input("\n🚀 Start training? (y/n): ").lower().strip()
    if proceed != 'y':
        print("Training cancelled.")
        return
    
    # Start training
    model_path, results = trainer.train_model(yaml_path)
    
    if model_path:
        print(f"\n✅ Training completed successfully!")
        print(f"📁 Model saved: {model_path}")
        
        # Evaluate model
        print(f"\n📊 Evaluating model performance...")
        trainer.evaluate_model(model_path)
        
        # Test detection
        print(f"\n🔍 Testing detection capabilities...")
        trainer.test_detection(model_path)
        
        print(f"\n🎉 Guns detection model ready for threat analysis!")
        print(f"   Model file: {model_path}")
        print(f"   Threat level: 95% for detected guns")
        print(f"   Usage: Load this model in your threat detection system")
        
    else:
        print("❌ Training failed!")

if __name__ == "__main__":
    main()
