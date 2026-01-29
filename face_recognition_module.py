"""
Face Recognition Module (OpenCV Haar Cascade)
Guaranteed Windows-safe implementation
"""

import cv2
import numpy as np
import pickle
import os


# =========================
# Face Recognition System
# =========================

class FaceRecognitionSystem:
    def __init__(self, encodings_path="data/encodings.pkl"):
        self.encodings_path = encodings_path
        self.known_encodings = []
        self.known_names = []

        # OpenCV Haar Cascade
        self.face_cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
        )

        self.load_encodings()

    # -------------------------
    # Load / Save Encodings
    # -------------------------

    def load_encodings(self):
        if os.path.exists(self.encodings_path):
            with open(self.encodings_path, "rb") as f:
                data = pickle.load(f)
                self.known_encodings = data.get("encodings", [])
                self.known_names = data.get("names", [])
            print(f"Loaded {len(self.known_names)} registered users")
        else:
            print("No existing face encodings found")

    def save_encodings(self):
        os.makedirs(os.path.dirname(self.encodings_path), exist_ok=True)
        with open(self.encodings_path, "wb") as f:
            pickle.dump(
                {
                    "encodings": self.known_encodings,
                    "names": self.known_names
                },
                f
            )

    # -------------------------
    # Face Utilities
    # -------------------------

    def _extract_face(self, frame):
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = self.face_cascade.detectMultiScale(
            gray,
            scaleFactor=1.2,
            minNeighbors=5,
            minSize=(80, 80)
        )

        if len(faces) == 0:
            return None

        x, y, w, h = faces[0]
        face = frame[y:y + h, x:x + w]

        face = cv2.resize(face, (100, 100))
        return face

    def _encode_face(self, face):
        gray = cv2.cvtColor(face, cv2.COLOR_BGR2GRAY)
        hist = cv2.calcHist([gray], [0], None, [256], [0, 256])
        hist = cv2.normalize(hist, hist).flatten()
        return hist

    # -------------------------
    # Register Face
    # -------------------------

    def register_face(self, frame, name):
        if name in self.known_names:
            return False, "User already registered"

        face = self._extract_face(frame)
        if face is None:
            return False, "No face detected"

        encoding = self._encode_face(face)

        self.known_encodings.append(encoding)
        self.known_names.append(name)
        self.save_encodings()

        return True, f"{name} registered successfully"

    # -------------------------
    # Recognize Face
    # -------------------------

    def recognize_face(self, frame):
        if not self.known_encodings:
            return None, 0

        face = self._extract_face(frame)
        if face is None:
            return None, 0

        encoding = self._encode_face(face)

        distances = [
            np.linalg.norm(encoding - known)
            for known in self.known_encodings
        ]

        min_distance = min(distances)
        index = distances.index(min_distance)

        if min_distance < 0.6:
            confidence = max(0.0, 1.0 - min_distance)
            return self.known_names[index], confidence

        return None, 0

    # -------------------------
    # User Management
    # -------------------------

    def get_registered_users(self):
        return list(set(self.known_names))

    def delete_user(self, name):
        indices = [i for i, n in enumerate(self.known_names) if n == name]

        if not indices:
            return False, "User not found"

        for i in sorted(indices, reverse=True):
            del self.known_encodings[i]
            del self.known_names[i]

        self.save_encodings()
        return True, f"{name} deleted successfully"
    
    def draw_face_boxes(self, frame, name=None, confidence=None):
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = self.face_cascade.detectMultiScale(
            gray,
            scaleFactor=1.3,
            minNeighbors=5,
            minSize=(80, 80)
        )

        for (x, y, w, h) in faces:
        # Draw rectangle
            cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)

            # Label text
            label = "Face"
            if name is not None and confidence is not None:
                label = f"{name} ({confidence:.2f})"

            cv2.putText(
                frame,
                label,
                (x, y - 10),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0, 255, 0),
                2
            )

        return frame



    
    def register_face_multiple_samples(self, frames, name):
        """
        Register a user using multiple captured frames
        """
        if name in self.known_names:
            return False, "User already registered"

        encodings = []

        for frame in frames:
            face = self._extract_face(frame)
            if face is None:
                continue

            encoding = self._encode_face(face)
            encodings.append(encoding)

        if len(encodings) < 3:
            return False, "Not enough valid face samples captured"

        # Average encoding for stability
        avg_encoding = np.mean(encodings, axis=0)

        self.known_encodings.append(avg_encoding)
        self.known_names.append(name)
        self.save_encodings()

        return True, f"{name} registered successfully with {len(encodings)} samples"



# =========================
# Liveness Detection
# =========================

class LivenessDetection:
    """
    Basic liveness checks using OpenCV
    (Size-based validation)
    """

    face_cascade = cv2.CascadeClassifier(
        cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
    )

    @staticmethod
    def check_face_size(frame, min_area_ratio=0.05):
        """
        Checks if face is large enough in the frame
        """
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

        faces = LivenessDetection.face_cascade.detectMultiScale(
            gray,
            scaleFactor=1.2,
            minNeighbors=5,
            minSize=(80, 80)
        )

        if len(faces) == 0:
            return False, "No face detected"

        h, w, _ = frame.shape
        frame_area = h * w

        x, y, fw, fh = faces[0]
        face_area = fw * fh

        if face_area / frame_area < min_area_ratio:
            return False, "Move closer to the camera"

        return True, "Face size OK"

    def check_liveness(self, frame):
        """
        Placeholder full liveness check
        """
        return True

