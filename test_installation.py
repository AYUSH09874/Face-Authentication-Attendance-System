"""
Test Script for Face Attendance System
Run this to verify installation and basic functionality
"""

import sys

def test_imports():
    """Test if all required packages are installed"""
    print("Testing package imports...")
    print("-" * 50)
    
    packages = {
        'cv2': 'opencv-python',
        'streamlit': 'streamlit',
        'numpy': 'numpy',
        'pandas': 'pandas',
        'PIL': 'pillow',
        'imutils': 'imutils'
    }
    
    failed = []
    versions = {}
    
    for package, name in packages.items():
        try:
            module = __import__(package)
            version = getattr(module, '__version__', 'unknown')
            versions[name] = version
            print(f"✅ {name:<20} - OK (v{version})")
        except ImportError as e:
            print(f"❌ {name:<20} - FAILED")
            failed.append(name)
    
    print("-" * 50)
    
    if failed:
        print(f"\n❌ {len(failed)} package(s) failed to import:")
        for pkg in failed:
            print(f"   - {pkg}")
        print("\nPlease install missing packages:")
        print("pip install -r requirements.txt")
        return False
    else:
        print("\n✅ All packages installed successfully!")
        return True

def test_opencv_cascade():
    """Test if Haar Cascade files are available"""
    print("\nTesting Haar Cascade availability...")
    print("-" * 50)
    
    try:
        import cv2
        import os
        
        # Check if Haar Cascade file exists
        cascade_path = cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
        
        if os.path.exists(cascade_path):
            print("✅ Haar Cascade file found")
            print(f"   Path: {cascade_path}")
            
            # Try to load it
            face_cascade = cv2.CascadeClassifier(cascade_path)
            if not face_cascade.empty():
                print("✅ Haar Cascade loaded successfully")
                return True
            else:
                print("❌ Haar Cascade file exists but failed to load")
                return False
        else:
            print("❌ Haar Cascade file not found")
            print(f"   Expected: {cascade_path}")
            return False
            
    except Exception as e:
        print(f"❌ Haar Cascade test failed: {str(e)}")
        return False

def test_camera():
    """Test if camera is accessible"""
    print("\nTesting camera access...")
    print("-" * 50)
    
    try:
        import cv2
        cap = cv2.VideoCapture(0)
        
        if not cap.isOpened():
            print("❌ Camera not accessible")
            print("   Possible solutions:")
            print("   1. Check camera permissions in OS settings")
            print("   2. Close other apps using camera (Zoom, Teams, etc.)")
            print("   3. Try different camera index (VideoCapture(1))")
            print("   4. Restart computer")
            return False
        
        ret, frame = cap.read()
        cap.release()
        
        if ret and frame is not None:
            print("✅ Camera is working!")
            print(f"   Resolution: {frame.shape[1]}x{frame.shape[0]}")
            print(f"   Channels: {frame.shape[2]}")
            return True
        else:
            print("❌ Could not capture frame from camera")
            return False
            
    except Exception as e:
        print(f"❌ Camera test failed: {str(e)}")
        return False

def test_face_detection():
    """Test basic face detection with Haar Cascade"""
    print("\nTesting face detection...")
    print("-" * 50)
    
    try:
        import cv2
        import numpy as np
        
        # Load Haar Cascade
        cascade_path = cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
        face_cascade = cv2.CascadeClassifier(cascade_path)
        
        if face_cascade.empty():
            print("❌ Failed to load Haar Cascade")
            return False
        
        # Create a test image (blank)
        test_image = np.zeros((480, 640, 3), dtype=np.uint8)
        gray = cv2.cvtColor(test_image, cv2.COLOR_BGR2GRAY)
        
        # Try to detect faces (should find none in blank image)
        faces = face_cascade.detectMultiScale(gray, 1.3, 5)
        
        print("✅ Face detection module is working!")
        print(f"   Detected {len(faces)} faces in test image (expected: 0)")
        print("   Haar Cascade classifier functional")
        return True
        
    except Exception as e:
        print(f"❌ Face detection test failed: {str(e)}")
        return False

def test_file_structure():
    """Test if file structure is correct"""
    print("\nChecking file structure...")
    print("-" * 50)
    
    import os
    
    required_files = [
        'app.py',
        'face_recognition_module.py',
        'attendance_manager.py',
        'requirements.txt',
        'README.md'
    ]
    
    missing = []
    
    for file in required_files:
        if os.path.exists(file):
            print(f"✅ {file:<30} - Found")
        else:
            print(f"❌ {file:<30} - Missing")
            missing.append(file)
    
    # Check if data directory can be created
    if not os.path.exists('data'):
        try:
            os.makedirs('data')
            print("✅ data/                       - Created")
        except Exception as e:
            print(f"❌ data/                       - Cannot create: {e}")
            missing.append('data/')
    else:
        print("✅ data/                       - Exists")
    
    print("-" * 50)
    
    if missing:
        print(f"\n❌ {len(missing)} file(s)/folder(s) missing:")
        for item in missing:
            print(f"   - {item}")
        return False
    else:
        print("\n✅ All required files present!")
        return True

def test_histogram_feature_extraction():
    """Test histogram-based feature extraction (used for face recognition)"""
    print("\nTesting feature extraction...")
    print("-" * 50)
    
    try:
        import cv2
        import numpy as np
        
        # Create a simple test image
        test_image = np.random.randint(0, 256, (100, 100), dtype=np.uint8)
        
        # Calculate histogram (256 bins)
        hist = cv2.calcHist([test_image], [0], None, [256], [0, 256])
        hist = cv2.normalize(hist, hist).flatten()
        
        if len(hist) == 256:
            print("✅ Histogram extraction working!")
            print(f"   Feature vector size: {len(hist)} dimensions")
            print("   Face recognition feature extraction functional")
            return True
        else:
            print("❌ Histogram size incorrect")
            return False
            
    except Exception as e:
        print(f"❌ Feature extraction test failed: {str(e)}")
        return False

def print_system_info():
    """Print system information"""
    print("\nSystem Information")
    print("=" * 50)
    
    import platform
    print(f"OS: {platform.system()} {platform.release()}")
    print(f"Python: {sys.version.split()[0]}")
    print(f"Architecture: {platform.machine()}")
    
    try:
        import cv2
        print(f"OpenCV: {cv2.__version__}")
    except:
        print("OpenCV: Not installed")
    
    try:
        import numpy as np
        print(f"NumPy: {np.__version__}")
    except:
        print("NumPy: Not installed")
    
    try:
        import streamlit
        print(f"Streamlit: {streamlit.__version__}")
    except:
        print("Streamlit: Not installed")
    
    try:
        import pandas as pd
        print(f"Pandas: {pd.__version__}")
    except:
        print("Pandas: Not installed")
    
    print("=" * 50)

def print_recommendations():
    """Print recommendations for best results"""
    print("\n📝 Recommendations for Best Results")
    print("=" * 50)
    print("✅ Use good lighting (front-facing light preferred)")
    print("✅ Position camera at eye level")
    print("✅ Stand 2-3 feet from camera")
    print("✅ Look directly at camera")
    print("✅ Keep neutral expression")
    print("✅ Remove sunglasses, hats, masks")
    print("✅ Clean camera lens before use")
    print("=" * 50)

def main():
    """Run all tests"""
    print("\n" + "=" * 50)
    print("Face Attendance System - Installation Test")
    print("=" * 50)
    
    print_system_info()
    
    tests = [
        ("Package Imports", test_imports),
        ("File Structure", test_file_structure),
        ("Haar Cascade Availability", test_opencv_cascade),
        ("Feature Extraction", test_histogram_feature_extraction),
        ("Camera Access", test_camera),
        ("Face Detection", test_face_detection),
    ]
    
    results = []
    
    for test_name, test_func in tests:
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"\n❌ Test '{test_name}' crashed: {str(e)}")
            results.append((test_name, False))
        print()
    
    # Summary
    print("\n" + "=" * 50)
    print("Test Summary")
    print("=" * 50)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} - {test_name}")
    
    print("-" * 50)
    print(f"Passed: {passed}/{total} tests")
    
    if passed == total:
        print("\n" + "=" * 50)
        print("🎉 All tests passed! System is ready to use.")
        print("=" * 50)
        print("\n▶️  To start the application, run:")
        print("   streamlit run app.py")
        print("\n📚 For usage instructions, see README.md")
        print_recommendations()
    else:
        print("\n" + "=" * 50)
        print(f"⚠️  {total - passed} test(s) failed.")
        print("=" * 50)
        print("\n🔧 Common solutions:")
        print("1. Install missing packages:")
        print("   pip install -r requirements.txt")
        print("\n2. Check camera permissions:")
        print("   Settings → Privacy → Camera")
        print("\n3. Close apps using camera:")
        print("   Zoom, Teams, Skype, etc.")
        print("\n4. Ensure all project files are present:")
        print("   app.py, face_recognition_module.py, attendance_manager.py")
        print("\n5. Restart computer (if camera issues persist)")
    
    print("=" * 50 + "\n")
    
    return passed == total

if __name__ == "__main__":
    try:
        success = main()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\nTest interrupted by user.")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n❌ Fatal error: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)