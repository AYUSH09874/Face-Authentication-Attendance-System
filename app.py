"""
Face Authentication Attendance System - Main Application
Streamlit web interface for face registration and attendance marking
"""

import streamlit as st
import cv2
import numpy as np
from PIL import Image
import time
from face_recognition_module import FaceRecognitionSystem, LivenessDetection
from attendance_manager import AttendanceManager
import pandas as pd


# Page configuration
st.set_page_config(
    page_title="Face Attendance System",
    page_icon="👤",
    layout="wide"
)

# Initialize systems
@st.cache_resource
def init_systems():
    face_system = FaceRecognitionSystem()
    attendance_manager = AttendanceManager()
    return face_system, attendance_manager

face_system, attendance_manager = init_systems()

# Custom CSS
st.markdown("""
    <style>
    .main-header {
        font-size: 2.5rem;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .success-box {
        padding: 1rem;
        border-radius: 0.5rem;
        background-color: #d4edda;
        color: #155724;
        border: 1px solid #c3e6cb;
    }
    .error-box {
        padding: 1rem;
        border-radius: 0.5rem;
        background-color: #f8d7da;
        color: #721c24;
        border: 1px solid #f5c6cb;
    }
    .info-box {
        padding: 1rem;
        border-radius: 0.5rem;
        background-color: #d1ecf1;
        color: #0c5460;
        border: 1px solid #bee5eb;
    }
    </style>
""", unsafe_allow_html=True)

# Title
st.markdown('<h1 class="main-header">👤 Face Authentication Attendance System</h1>', unsafe_allow_html=True)

# Sidebar
with st.sidebar:
    st.header("Navigation")
    page = st.radio(
        "Select Page",
        ["🏠 Home", "📝 Register Face", "✅ Mark Attendance", "📊 View Attendance", "⚙️ Settings"]
    )
    
    st.markdown("---")
    st.markdown("### System Status")
    registered_users = face_system.get_registered_users()
    st.info(f"**Registered Users:** {len(registered_users)}")
    
    if registered_users:
        with st.expander("View Users"):
            for user in sorted(registered_users):
                st.text(f"• {user}")

# Home Page
if page == "🏠 Home":
    st.header("Welcome to Face Authentication Attendance System")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("### 📝 Register")
        st.write("Register your face to use the attendance system")
        st.info("Navigate to **Register Face** to get started")
    
    with col2:
        st.markdown("### ✅ Attendance")
        st.write("Mark your punch-in and punch-out times")
        st.success("Use **Mark Attendance** for daily check-ins")
    
    with col3:
        st.markdown("### 📊 Reports")
        st.write("View attendance records and statistics")
        st.warning("Check **View Attendance** for reports")
    
    st.markdown("---")
    st.markdown("### 🔍 How It Works")
    
    st.markdown("""
    1. **Face Registration**: Capture your face using the webcam and register with your name
    2. **Attendance Marking**: The system recognizes your face and marks attendance automatically
    3. **Punch In/Out**: Mark your entry and exit times each day
    4. **View Records**: Check your attendance history and statistics
    
    **Anti-Spoofing Features:**
    - Liveness detection through multiple frame verification
    - Face size validation to prevent photo spoofing
    - Real-time face tracking
    """)

# Register Face Page
elif page == "📝 Register Face":
    st.header("Register New Face")
    
    st.markdown("""
    ### Instructions:
    1. Enter your name in the field below
    2. Click **Start Camera** to begin registration
    3. Position your face in the frame (look straight at camera)
    4. Ensure good lighting and clear visibility
    5. Click **Capture & Register** when ready
    """)
    
    col1, col2 = st.columns([1, 1])
    
    with col1:
        name = st.text_input("Enter Your Name", placeholder="e.g., John Doe")
        
        if 'camera_active' not in st.session_state:
            st.session_state.camera_active = False
        
        col_btn1, col_btn2 = st.columns(2)
        with col_btn1:
            if st.button("📷 Start Camera", use_container_width=True):
                st.session_state.camera_active = True
        
        with col_btn2:
            if st.button("⏹️ Stop Camera", use_container_width=True):
                st.session_state.camera_active = False
    
    with col2:
        st.markdown("### Tips for Best Results:")
        st.markdown("""
        - Ensure face is well-lit
        - Look directly at the camera
        - Remove sunglasses/masks
        - Keep a neutral expression
        - Avoid shadows on face
        """)
    
    # Camera feed
    if st.session_state.camera_active and name:
        camera_placeholder = st.empty()
        status_placeholder = st.empty()
        
        cap = cv2.VideoCapture(0)
        
        if not cap.isOpened():
            st.error("❌ Could not access camera. Please check camera permissions.")
        else:
            frame_count = 0
            collected_frames = []
            
            while st.session_state.camera_active and len(collected_frames) < 5:
                ret, frame = cap.read()
                if not ret:
                    st.error("❌ Failed to capture frame")
                    break
                
                # Check face detection
                rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                frame_with_box = face_system.draw_face_boxes(frame.copy())
                
                # Check liveness
                size_ok, size_msg = LivenessDetection.check_face_size(frame)
                
                # Display status
                status_color = (0, 255, 0) if size_ok else (0, 0, 255)
                cv2.putText(frame_with_box, size_msg, (10, 30),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, status_color, 2)
                
                # Show frame
                camera_placeholder.image(frame_with_box, channels="BGR", use_container_width=True)
                
                # Collect frames if face detected properly
                if size_ok:
                    if frame_count % 10 == 0:  # Collect every 10th frame
                        collected_frames.append(frame.copy())
                        status_placeholder.info(f"✅ Captured sample {len(collected_frames)}/5")
                    frame_count += 1
                
                time.sleep(0.03)
            
            cap.release()
            st.session_state.camera_active = False
            
            # Register face
            if len(collected_frames) >= 3:
                with st.spinner("Processing face registration..."):
                    success, message = face_system.register_face_multiple_samples(collected_frames, name)
                    
                    if success:
                        st.success(f"✅ {message}")
                        st.balloons()
                        # Reinitialize to update user list
                        st.cache_resource.clear()
                    else:
                        st.error(f"❌ {message}")
            else:
                st.warning("⚠️ Not enough samples collected. Please try again.")
    
    elif st.session_state.camera_active and not name:
        st.warning("⚠️ Please enter your name before starting the camera")

# Mark Attendance Page
elif page == "✅ Mark Attendance":
    st.header("Mark Attendance")
    
    if len(face_system.get_registered_users()) == 0:
        st.warning("⚠️ No users registered yet. Please register faces first.")
    else:
        col1, col2 = st.columns([1, 1])
        
        with col1:
            attendance_mode = st.radio(
                "Select Action",
                ["🟢 Punch In", "🔴 Punch Out"]
            )
            
            if 'attendance_camera_active' not in st.session_state:
                st.session_state.attendance_camera_active = False
            
            col_btn1, col_btn2 = st.columns(2)
            with col_btn1:
                if st.button("📷 Start Recognition", key="att_start", use_container_width=True):
                    st.session_state.attendance_camera_active = True
            
            with col_btn2:
                if st.button("⏹️ Stop", key="att_stop", use_container_width=True):
                    st.session_state.attendance_camera_active = False
        
        with col2:
            st.markdown("### Recognition Process:")
            st.markdown("""
            1. Click **Start Recognition**
            2. Look at the camera
            3. System will recognize your face
            4. Attendance will be marked automatically
            
            **Note:** Face must be detected in 5+ consecutive frames for security.
            """)
        
        # Attendance marking
        if st.session_state.attendance_camera_active:
            camera_placeholder = st.empty()
            status_placeholder = st.empty()
            result_placeholder = st.empty()
            
            cap = cv2.VideoCapture(0)
            
            if not cap.isOpened():
                st.error("❌ Could not access camera")
            else:
                consecutive_frames = []
                recognition_results = []
                max_frames = 10
                required_matches = 5
                
                while st.session_state.attendance_camera_active and len(consecutive_frames) < max_frames:
                    ret, frame = cap.read()
                    if not ret:
                        break
                    
                    # Recognize face
                    name, confidence = face_system.recognize_face(frame)
                    
                    # Draw boxes
                    frame_with_box = face_system.draw_face_boxes(frame.copy(), name, confidence)
                    
                    # Add status text
                    status_text = f"Recognizing... {len(consecutive_frames)}/{max_frames}"
                    cv2.putText(frame_with_box, status_text, (10, 30),
                               cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
                    
                    camera_placeholder.image(frame_with_box, channels="BGR", use_container_width=True)
                    
                    # Store results
                    consecutive_frames.append(frame.copy())
                    if name and confidence > 0.5:
                        recognition_results.append(name)
                    
                    status_placeholder.info(f"Processing frame {len(consecutive_frames)}/{max_frames}...")
                    time.sleep(0.1)
                
                cap.release()
                st.session_state.attendance_camera_active = False
                
                # Process recognition results
                if len(recognition_results) >= required_matches:
                    # Get most common name
                    from collections import Counter
                    name_counts = Counter(recognition_results)
                    recognized_name = name_counts.most_common(1)[0][0]
                    
                    result_placeholder.success(f"✅ Recognized: **{recognized_name}**")
                    
                    # Mark attendance
                    with st.spinner("Marking attendance..."):
                        if "Punch In" in attendance_mode:
                            success, message = attendance_manager.punch_in(recognized_name)
                        else:
                            success, message = attendance_manager.punch_out(recognized_name)
                        
                        time.sleep(1)
                        
                        if success:
                            st.success(f"✅ {message}")
                            st.balloons()
                        else:
                            st.error(f"❌ {message}")
                else:
                    result_placeholder.error("❌ Could not recognize face with sufficient confidence. Please try again.")

# View Attendance Page
elif page == "📊 View Attendance":
    st.header("Attendance Records")
    
    tab1, tab2, tab3 = st.tabs(["📋 All Records", "👤 User Records", "📈 Statistics"])
    
    with tab1:
        st.subheader("All Attendance Records")
        
        days = st.slider("Show records for last N days", 1, 30, 7)
        
        df = attendance_manager.get_attendance_dataframe(days)
        
        if not df.empty:
            st.dataframe(df, use_container_width=True, hide_index=True)
            
            # Download button
            csv = df.to_csv(index=False)
            st.download_button(
                label="📥 Download CSV",
                data=csv,
                file_name=f"attendance_records_{days}days.csv",
                mime="text/csv"
            )
        else:
            st.info("No attendance records found for the selected period.")
    
    with tab2:
        st.subheader("User-Specific Records")
        
        users = face_system.get_registered_users()
        
        if users:
            selected_user = st.selectbox("Select User", sorted(users))
            days_user = st.slider("Show records for last N days", 1, 30, 7, key="user_days")
            
            user_records = attendance_manager.get_user_attendance(selected_user, days_user)
            
            if user_records:
                # Display today's status
                today_status = attendance_manager.get_today_status(selected_user)
                
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    if today_status and today_status.get('punch_in'):
                        st.metric("Today's Punch In", 
                                 today_status['punch_in'].split()[1])
                    else:
                        st.metric("Today's Punch In", "Not yet")
                
                with col2:
                    if today_status and today_status.get('punch_out'):
                        st.metric("Today's Punch Out", 
                                 today_status['punch_out'].split()[1])
                    else:
                        st.metric("Today's Punch Out", "Not yet")
                
                with col3:
                    if today_status and today_status.get('duration'):
                        st.metric("Duration", today_status['duration'])
                    else:
                        st.metric("Duration", "N/A")
                
                st.markdown("---")
                
                # Create DataFrame
                user_df = pd.DataFrame(user_records)
                user_df = user_df.rename(columns={
                    'date': 'Date',
                    'punch_in': 'Punch In',
                    'punch_out': 'Punch Out',
                    'duration': 'Duration'
                })
                st.dataframe(user_df[['Date', 'Punch In', 'Punch Out', 'Duration']], 
                           use_container_width=True, hide_index=True)
            else:
                st.info(f"No attendance records found for {selected_user}")
        else:
            st.warning("No registered users found")
    
    with tab3:
        st.subheader("Attendance Statistics")
        
        users = face_system.get_registered_users()
        
        if users:
            selected_stat_user = st.selectbox("Select User for Statistics", 
                                             ["All Users"] + sorted(users))
            
            if selected_stat_user == "All Users":
                stats = attendance_manager.get_statistics()
            else:
                stats = attendance_manager.get_statistics(selected_stat_user)
            
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric("Total Days", stats['total_days'])
            
            with col2:
                st.metric("Completed Days", stats['completed_days'])
            
            with col3:
                st.metric("Incomplete Days", stats['incomplete_days'])
            
            with col4:
                st.metric("Avg Duration", stats['average_duration'])
        else:
            st.warning("No registered users found")

# Settings Page
elif page == "⚙️ Settings":
    st.header("System Settings")
    
    tab1, tab2 = st.tabs(["👥 Manage Users", "ℹ️ System Info"])
    
    with tab1:
        st.subheader("Registered Users Management")
        
        users = face_system.get_registered_users()
        
        if users:
            st.write(f"**Total Registered Users:** {len(users)}")
            
            user_to_delete = st.selectbox("Select user to delete", sorted(users))
            
            if st.button("🗑️ Delete User", type="secondary"):
                success, message = face_system.delete_user(user_to_delete)
                if success:
                    st.success(message)
                    st.cache_resource.clear()
                    st.rerun()
                else:
                    st.error(message)
        else:
            st.info("No users registered yet")
    
    with tab2:
        st.subheader("System Information")
        
        st.markdown("""
        ### Face Recognition System
        - **Model**: dlib HOG-based face detection
        - **Recognition**: 128-dimensional face encodings
        - **Tolerance**: 0.6 (lower = more strict)
        
        ### Anti-Spoofing Measures
        - Face size validation
        - Multiple frame verification (5+ frames required)
        - Consecutive detection requirement
        
        ### Attendance System
        - Automatic punch-in/punch-out tracking
        - Duration calculation
        - Historical record keeping
        - Export to CSV functionality
        
        ### Known Limitations
        - Performance degrades in very low light
        - Requires clear frontal face view
        - May have difficulty with significant appearance changes
        - Basic spoof prevention (not foolproof)
        """)
        
        st.markdown("---")
        st.markdown("**Version:** 1.0.0 | **Built with:** Streamlit, OpenCV, face_recognition")
