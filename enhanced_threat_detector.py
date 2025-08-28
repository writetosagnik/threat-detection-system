import cv2
import numpy as np
from ultralytics import YOLO
import time
import json
import os
from datetime import datetime
import torch

# Force CPU usage for consistency
os.environ['CUDA_VISIBLE_DEVICES'] = ''

class ThreatDetector:
    """
    Advanced threat detection system using trained guns detection model
    """
    
    def __init__(self, model_path="guns_detector_cpu_optimized.pt"):
        """
        Initialize the threat detector with the trained guns model
        
        Args:
            model_path (str): Path to the trained YOLO model
        """
        print("🎯 Initializing Enhanced Threat Detection System...")
        
        # Initialize tracking variables
        self.model_path = model_path
        self.detection_history = []
        self.frame_count = 0  # Track total frames processed
        
        # Load the trained guns detection model
        try:
            self.model = YOLO(model_path)
            print(f"✅ Loaded trained guns model: {model_path}")
        except Exception as e:
            print(f"❌ Error loading model: {e}")
            print("🔄 Falling back to default YOLOv8 model...")
            self.model = YOLO('yolov8n.pt')
        
        # Enhanced threat levels for detected objects
        self.threat_levels = {
            # Weapons (High Threat)
            'gun': 95,
            'knife': 85,
            'rifle': 98,
            'pistol': 95,
            'sword': 80,
            'axe': 75,
            
            # Potential weapons (Medium Threat)
            'scissors': 40,
            'hammer': 60,
            'baseball bat': 55,
            
            # General objects (Low Threat)
            'person': 20,
            'bottle': 15,
            'cell phone': 5,
            'backpack': 25,
            'handbag': 20,
            'suitcase': 30,
            
            # Default for unknown objects
            'unknown': 10
        }
        
        # Detection history for analysis
        self.detection_history = []
        
        # Performance metrics
        self.frame_count = 0
        self.start_time = time.time()
        
        print("🚀 Threat Detection System Ready!")
        print(f"   Model: {model_path}")
        print(f"   Device: CPU")
        print(f"   Classes: {len(self.model.names) if hasattr(self.model, 'names') else 'Unknown'}")
    
    def get_threat_level(self, class_name):
        """
        Get threat level for detected object
        
        Args:
            class_name (str): Name of detected class
            
        Returns:
            int: Threat level (0-100)
        """
        # Normalize class name
        class_name = class_name.lower().strip()
        
        # Check for exact match
        if class_name in self.threat_levels:
            return self.threat_levels[class_name]
        
        # Check for partial matches
        for key, value in self.threat_levels.items():
            if key in class_name or class_name in key:
                return value
        
        # Default threat level
        return self.threat_levels['unknown']
    
    def get_threat_color(self, threat_level):
        """
        Get color based on threat level
        
        Args:
            threat_level (int): Threat level (0-100)
            
        Returns:
            tuple: BGR color tuple
        """
        if threat_level >= 80:
            return (0, 0, 255)  # Red - High threat
        elif threat_level >= 50:
            return (0, 165, 255)  # Orange - Medium threat
        elif threat_level >= 20:
            return (0, 255, 255)  # Yellow - Low threat
        else:
            return (0, 255, 0)  # Green - Very low threat
    
    def detect_threats(self, frame, confidence_threshold=0.25):
        """
        Detect threats in a frame
        
        Args:
            frame: Input image frame
            confidence_threshold (float): Minimum confidence for detection
            
        Returns:
            tuple: (annotated_frame, detections, max_threat_level)
        """
        # Increment frame counter
        self.frame_count += 1
        
        # Run inference
        results = self.model(frame, conf=confidence_threshold, device='cpu')
        
        detections = []
        max_threat_level = 0
        annotated_frame = frame.copy()
        
        # Process results
        for r in results:
            boxes = r.boxes
            if boxes is not None:
                for box in boxes:
                    # Extract detection info
                    x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                    confidence = float(box.conf[0].cpu().numpy())
                    class_id = int(box.cls[0].cpu().numpy())
                    
                    # Get class name
                    if hasattr(self.model, 'names'):
                        class_name = self.model.names[class_id]
                    else:
                        class_name = f"class_{class_id}"
                    
                    # Calculate threat level
                    threat_level = self.get_threat_level(class_name)
                    max_threat_level = max(max_threat_level, threat_level)
                    
                    # Create detection record
                    detection = {
                        'class': class_name,
                        'confidence': confidence,
                        'threat_level': threat_level,
                        'bbox': (int(x1), int(y1), int(x2), int(y2)),
                        'timestamp': datetime.now().isoformat()
                    }
                    detections.append(detection)
                    
                    # Draw bounding box and label
                    color = self.get_threat_color(threat_level)
                    
                    # Draw rectangle
                    cv2.rectangle(annotated_frame, (int(x1), int(y1)), (int(x2), int(y2)), color, 2)
                    
                    # Prepare label text
                    label = f"{class_name}: {confidence:.2f}"
                    threat_text = f"Threat: {threat_level}%"
                    
                    # Calculate text size
                    (text_width, text_height), _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 2)
                    (threat_width, threat_height), _ = cv2.getTextSize(threat_text, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 2)
                    
                    # Draw background rectangles for text
                    cv2.rectangle(annotated_frame, (int(x1), int(y1) - text_height - 10), 
                                (int(x1) + text_width, int(y1)), color, -1)
                    cv2.rectangle(annotated_frame, (int(x1), int(y2)), 
                                (int(x1) + threat_width, int(y2) + threat_height + 10), color, -1)
                    
                    # Draw text
                    cv2.putText(annotated_frame, label, (int(x1), int(y1) - 5), 
                              cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
                    cv2.putText(annotated_frame, threat_text, (int(x1), int(y2) + threat_height + 5), 
                              cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 2)
        
        return annotated_frame, detections, max_threat_level
    
    def add_frame_info(self, frame, detections, max_threat_level):
        """
        Add information overlay to frame
        
        Args:
            frame: Input frame
            detections: List of detections
            max_threat_level: Maximum threat level in frame
            
        Returns:
            frame: Frame with overlay information
        """
        self.frame_count += 1
        current_time = time.time()
        fps = self.frame_count / (current_time - self.start_time)
        
        # Frame info
        height, width = frame.shape[:2]
        info_text = [
            f"THREAT DETECTION SYSTEM - Enhanced Guns Model",
            f"Frame: {self.frame_count} | FPS: {fps:.1f}",
            f"Detections: {len(detections)} | Max Threat: {max_threat_level}%",
            f"Status: {'🚨 HIGH ALERT' if max_threat_level >= 80 else '⚠️ MEDIUM ALERT' if max_threat_level >= 50 else '✅ NORMAL'}"
        ]
        
        # Draw info background
        info_height = len(info_text) * 25 + 20
        cv2.rectangle(frame, (10, 10), (width - 10, info_height), (0, 0, 0), -1)
        cv2.rectangle(frame, (10, 10), (width - 10, info_height), (255, 255, 255), 2)
        
        # Draw info text
        for i, text in enumerate(info_text):
            y_pos = 35 + i * 25
            color = (0, 0, 255) if max_threat_level >= 80 else (0, 165, 255) if max_threat_level >= 50 else (0, 255, 0)
            cv2.putText(frame, text, (20, y_pos), cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)
        
        return frame
    
    def save_detection_log(self, detections, max_threat_level):
        """
        Save detection log to file
        
        Args:
            detections: List of detections
            max_threat_level: Maximum threat level
        """
        if detections:  # Only save if there are detections
            log_entry = {
                'timestamp': datetime.now().isoformat(),
                'frame_number': self.frame_count,
                'max_threat_level': max_threat_level,
                'detections': detections
            }
            
            self.detection_history.append(log_entry)
            
            # Save to file every 10 high-threat detections
            if max_threat_level >= 50 and len(self.detection_history) % 10 == 0:
                filename = f"enhanced_threat_log_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
                try:
                    with open(filename, 'w') as f:
                        json.dump(self.detection_history, f, indent=2)
                    print(f"💾 Threat log saved: {filename}")
                except Exception as e:
                    print(f"❌ Error saving log: {e}")
    
    def run_camera_detection(self, camera_id=0, save_detections=True):
        """
        Run real-time threat detection on camera feed
        
        Args:
            camera_id (int): Camera device ID
            save_detections (bool): Whether to save detection logs
        """
        print(f"🎥 Starting camera detection (Camera ID: {camera_id})...")
        print("Press 'q' to quit, 's' to save screenshot")
        
        cap = cv2.VideoCapture(camera_id)
        
        if not cap.isOpened():
            print(f"❌ Error: Could not open camera {camera_id}")
            return
        
        # Set camera properties
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        cap.set(cv2.CAP_PROP_FPS, 30)
        
        print("✅ Camera initialized successfully!")
        
        try:
            while True:
                ret, frame = cap.read()
                if not ret:
                    print("❌ Error reading from camera")
                    break
                
                # Detect threats
                annotated_frame, detections, max_threat_level = self.detect_threats(frame)
                
                # Add frame information
                annotated_frame = self.add_frame_info(annotated_frame, detections, max_threat_level)
                
                # Save detection log
                if save_detections:
                    self.save_detection_log(detections, max_threat_level)
                
                # Display frame
                cv2.imshow('Enhanced Threat Detection System', annotated_frame)
                
                # Handle key presses
                key = cv2.waitKey(1) & 0xFF
                if key == ord('q'):
                    break
                elif key == ord('s'):
                    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                    filename = f"threat_detection_{timestamp}.jpg"
                    cv2.imwrite(filename, annotated_frame)
                    print(f"📸 Screenshot saved: {filename}")
        
        except KeyboardInterrupt:
            print("\n⏹️ Detection stopped by user")
        
        finally:
            cap.release()
            cv2.destroyAllWindows()
            print("🎬 Camera detection completed")
            
            # Generate and display summary
            self.display_threat_summary()
            
            # Save final log
            if save_detections and self.detection_history:
                filename = f"final_threat_log_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
                try:
                    with open(filename, 'w') as f:
                        json.dump(self.detection_history, f, indent=2)
                    print(f"💾 Final threat log saved: {filename}")
                except Exception as e:
                    print(f"❌ Error saving final log: {e}")
    
    def run_video_detection(self, video_path, save_output=True, save_detections=True):
        """
        Run threat detection on video file
        
        Args:
            video_path (str): Path to video file
            save_output (bool): Whether to save output video
            save_detections (bool): Whether to save detection logs
        """
        print(f"🎬 Starting video detection: {video_path}")
        
        cap = cv2.VideoCapture(video_path)
        
        if not cap.isOpened():
            print(f"❌ Error: Could not open video file {video_path}")
            return
        
        # Get video properties
        fps = int(cap.get(cv2.CAP_PROP_FPS))
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        duration = total_frames / fps if fps > 0 else 0
        
        print(f"📊 Video Info:")
        print(f"   Resolution: {width}x{height}")
        print(f"   FPS: {fps}")
        print(f"   Total Frames: {total_frames}")
        print(f"   Duration: {duration:.1f} seconds")
        
        # Setup output video writer
        output_writer = None
        if save_output:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            output_path = f"threat_detection_output_{timestamp}.mp4"
            fourcc = cv2.VideoWriter_fourcc(*'mp4v')
            output_writer = cv2.VideoWriter(output_path, fourcc, fps, (width, height))
            print(f"💾 Output will be saved to: {output_path}")
        
        print("🔍 Processing video... Press 'q' to stop early")
        
        frame_number = 0
        try:
            while True:
                ret, frame = cap.read()
                if not ret:
                    break
                
                frame_number += 1
                progress = (frame_number / total_frames) * 100 if total_frames > 0 else 0
                
                # Detect threats
                annotated_frame, detections, max_threat_level = self.detect_threats(frame)
                
                # Add frame information
                annotated_frame = self.add_frame_info(annotated_frame, detections, max_threat_level)
                
                # Add progress information
                progress_text = f"Progress: {frame_number}/{total_frames} ({progress:.1f}%)"
                cv2.putText(annotated_frame, progress_text, (20, height - 30), 
                          cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
                
                # Save detection log
                if save_detections:
                    self.save_detection_log(detections, max_threat_level)
                
                # Write to output video
                if output_writer:
                    output_writer.write(annotated_frame)
                
                # Display frame (optional - can be commented out for faster processing)
                cv2.imshow('Video Threat Detection', annotated_frame)
                
                # Check for user interrupt
                key = cv2.waitKey(1) & 0xFF
                if key == ord('q'):
                    print("\n⏹️ Video processing stopped by user")
                    break
                
                # Print progress every 100 frames
                if frame_number % 100 == 0:
                    print(f"📈 Processed {frame_number}/{total_frames} frames ({progress:.1f}%)")
        
        except KeyboardInterrupt:
            print("\n⏹️ Video processing stopped by user")
        
        finally:
            cap.release()
            if output_writer:
                output_writer.release()
                print(f"✅ Output video saved: {output_path}")
            cv2.destroyAllWindows()
            print("🎬 Video processing completed")
            
            # Generate and display summary
            self.display_threat_summary()
            
            # Save final log
            if save_detections and self.detection_history:
                filename = f"video_threat_log_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
                try:
                    with open(filename, 'w') as f:
                        json.dump(self.detection_history, f, indent=2)
                    print(f"💾 Video threat log saved: {filename}")
                except Exception as e:
                    print(f"❌ Error saving log: {e}")
    
    def display_threat_summary(self):
        """
        Display comprehensive threat detection summary
        """
        if not self.detection_history:
            print("\n📊 THREAT DETECTION SUMMARY")
            print("=" * 50)
            print("No threats detected during session.")
            return
        
        print("\n📊 THREAT DETECTION SUMMARY")
        print("=" * 50)
        
        # Calculate statistics
        total_detections = len(self.detection_history)
        total_objects = sum(len(entry['detections']) for entry in self.detection_history)
        
        # Threat level statistics
        threat_levels = [entry['max_threat_level'] for entry in self.detection_history]
        avg_threat = sum(threat_levels) / len(threat_levels) if threat_levels else 0
        max_threat = max(threat_levels) if threat_levels else 0
        
        # Count by threat categories
        high_threat_frames = sum(1 for t in threat_levels if t >= 80)
        medium_threat_frames = sum(1 for t in threat_levels if 50 <= t < 80)
        low_threat_frames = sum(1 for t in threat_levels if 20 <= t < 50)
        
        # Object type statistics
        object_counts = {}
        threat_by_object = {}
        
        for entry in self.detection_history:
            for detection in entry['detections']:
                obj_class = detection['class']
                threat_level = detection['threat_level']
                
                # Count objects
                object_counts[obj_class] = object_counts.get(obj_class, 0) + 1
                
                # Track threat levels by object
                if obj_class not in threat_by_object:
                    threat_by_object[obj_class] = []
                threat_by_object[obj_class].append(threat_level)
        
        # Time analysis
        if self.detection_history:
            start_time = datetime.fromisoformat(self.detection_history[0]['timestamp'])
            end_time = datetime.fromisoformat(self.detection_history[-1]['timestamp'])
            session_duration = (end_time - start_time).total_seconds()
        else:
            session_duration = 0
        
        # Display summary
        print(f"🕐 Session Duration: {session_duration:.1f} seconds")
        print(f"📹 Total Frames Processed: {self.frame_count}")
        print(f"⚠️  Frames with Detections: {total_detections}")
        print(f"🎯 Total Objects Detected: {total_objects}")
        print(f"📊 Average Threat Level: {avg_threat:.1f}%")
        print(f"🚨 Maximum Threat Level: {max_threat}%")
        print()
        
        # Threat level breakdown
        print("🔥 THREAT LEVEL BREAKDOWN:")
        print(f"   🔴 High Threat (≥80%): {high_threat_frames} frames")
        print(f"   🟠 Medium Threat (50-79%): {medium_threat_frames} frames")
        print(f"   🟡 Low Threat (20-49%): {low_threat_frames} frames")
        print()
        
        # Object detection summary
        print("🎯 DETECTED OBJECTS:")
        sorted_objects = sorted(object_counts.items(), key=lambda x: x[1], reverse=True)
        for obj_class, count in sorted_objects:
            avg_threat_obj = sum(threat_by_object[obj_class]) / len(threat_by_object[obj_class])
            max_threat_obj = max(threat_by_object[obj_class])
            print(f"   {obj_class}: {count} detections (Avg: {avg_threat_obj:.1f}%, Max: {max_threat_obj}%)")
        print()
        
        # Critical incidents
        critical_incidents = [entry for entry in self.detection_history if entry['max_threat_level'] >= 80]
        if critical_incidents:
            print("🚨 CRITICAL INCIDENTS (≥80% Threat):")
            for incident in critical_incidents[:5]:  # Show first 5 critical incidents
                timestamp = datetime.fromisoformat(incident['timestamp']).strftime('%H:%M:%S')
                threat_level = incident['max_threat_level']
                objects = [det['class'] for det in incident['detections']]
                print(f"   {timestamp} - Threat: {threat_level}% - Objects: {', '.join(set(objects))}")
            
            if len(critical_incidents) > 5:
                print(f"   ... and {len(critical_incidents) - 5} more critical incidents")
            print()
        
        # Recommendations
        print("💡 RECOMMENDATIONS:")
        if max_threat >= 90:
            print("   🚨 IMMEDIATE ACTION REQUIRED - Very high threat detected")
        elif max_threat >= 80:
            print("   ⚠️  High threat detected - Review security protocols")
        elif max_threat >= 50:
            print("   📋 Medium threat detected - Monitor situation")
        else:
            print("   ✅ No significant threats detected")
        
        # Performance stats
        avg_fps = self.frame_count / session_duration if session_duration > 0 else 0
        print(f"\n⚡ PERFORMANCE STATS:")
        print(f"   Average FPS: {avg_fps:.1f}")
        print(f"   Detection Rate: {(total_detections/self.frame_count)*100:.1f}% of frames")
        print()
        
        print("=" * 50)

def main():
    """
    Main function to run the Enhanced Threat Detection System
    """
    print("🛡️ Enhanced Threat Detection System")
    print("=" * 50)
    print("Specialized in weapon and firearm detection")
    print("Model: guns_detector_cpu_optimized.pt")
    print("Threat Level: 95% for gun detections")
    print("=" * 50)
    
    # Initialize detector
    detector = ThreatDetector()
    
    # Check model status
    if not detector.model:
        print("❌ Failed to initialize detection model")
        return
    
    print("\nSelect detection mode:")
    print("1. 📷 Real-time camera detection")
    print("2. 🎬 Video file detection")
    print("3. 🖼️  Single image detection")
    print("4. ℹ️  Model information")
    
    try:
        choice = input("\nEnter your choice (1-4): ").strip()
        
        if choice == '1':
            # Camera detection
            print("\n🎥 Camera Detection Mode")
            try:
                camera_id = int(input("Enter camera ID (default 0): ") or "0")
            except ValueError:
                camera_id = 0
            
            save_logs = input("Save detection logs? (y/N): ").lower().startswith('y')
            detector.run_camera_detection(camera_id=camera_id, save_detections=save_logs)
            
        elif choice == '2':
            # Video file detection
            print("\n🎬 Video File Detection Mode")
            video_path = input("Enter video file path: ").strip().strip('"')
            
            if not video_path:
                print("❌ No video path provided")
                return
            
            if not os.path.exists(video_path):
                print(f"❌ Video file not found: {video_path}")
                return
            
            save_output = input("Save output video? (Y/n): ").lower() != 'n'
            save_logs = input("Save detection logs? (Y/n): ").lower() != 'n'
            
            detector.run_video_detection(
                video_path=video_path,
                save_output=save_output,
                save_detections=save_logs
            )
            
        elif choice == '3':
            # Single image detection
            print("\n🖼️ Single Image Detection Mode")
            image_path = input("Enter image file path: ").strip().strip('"')
            
            if not image_path:
                print("❌ No image path provided")
                return
            
            if not os.path.exists(image_path):
                print(f"❌ Image file not found: {image_path}")
                return
            
            # Load and process image
            image = cv2.imread(image_path)
            if image is None:
                print(f"❌ Could not load image: {image_path}")
                return
            
            print(f"🔍 Processing image: {os.path.basename(image_path)}")
            annotated_image, detections, max_threat_level = detector.detect_threats(image)
            
            # Add information overlay
            annotated_image = detector.add_frame_info(annotated_image, detections, max_threat_level)
            
            # Display results
            print(f"\n📊 Detection Results:")
            print(f"   Objects detected: {len(detections)}")
            print(f"   Maximum threat level: {max_threat_level}%")
            
            for i, detection in enumerate(detections, 1):
                print(f"   {i}. {detection['class']} (Confidence: {detection['confidence']:.1%}, Threat: {detection['threat_level']}%)")
            
            # Save result
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            output_path = f"detection_result_{timestamp}.jpg"
            cv2.imwrite(output_path, annotated_image)
            print(f"📸 Result saved: {output_path}")
            
            # Show image
            cv2.imshow('Threat Detection Result', annotated_image)
            print("Press any key to close the image window...")
            cv2.waitKey(0)
            cv2.destroyAllWindows()
            
        elif choice == '4':
            # Model information
            print("\n📊 Model Information:")
            print(f"   Model: {detector.model_path}")
            print(f"   Model size: {os.path.getsize(detector.model_path) / (1024*1024):.1f} MB")
            print(f"   Input size: 416x416 pixels")
            print(f"   Framework: YOLOv8 Nano (Ultralytics)")
            print(f"   Training dataset: guns-object-detection (333 images)")
            print(f"   Performance: 84.8% mAP50, 84.6% Recall, 77.6% Precision")
            print(f"   Inference time: ~30-60ms (CPU)")
            print(f"   Specialized for: Gun/firearm detection")
            print(f"   Threat assignment: 95% for gun detections")
            
        else:
            print("❌ Invalid choice. Please select 1-4.")
            
    except KeyboardInterrupt:
        print("\n⏹️ Program interrupted by user")
    except Exception as e:
        print(f"❌ Error: {e}")
    
    print("\n👋 Thank you for using Enhanced Threat Detection System!")


if __name__ == "__main__":
    main()
