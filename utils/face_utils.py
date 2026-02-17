import cv2
import numpy as np
from scipy.spatial import distance as dist

# Eye Aspect Ratio constant
EYE_AR_THRESH = 0.2
EYE_AR_CONSEC_FRAMES = 3

# Try to import dlib, skip if not available
try:
    import dlib
    detector = dlib.get_frontal_face_detector()
    predictor = dlib.shape_predictor("models/shape_predictor_68_face_landmarks.dat")
    DLIB_AVAILABLE = True
except ImportError:
    print("dlib not available, using OpenCV face detection instead")
    DLIB_AVAILABLE = False
    detector = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
    predictor = None

# Try to import face_recognition
try:
    import face_recognition
    FACE_RECOGNITION_AVAILABLE = True
except ImportError:
    print("face_recognition not available")
    FACE_RECOGNITION_AVAILABLE = False

def calculate_ear(eye):
    A = dist.euclidean(eye[1], eye[5])
    B = dist.euclidean(eye[2], eye[4])
    C = dist.euclidean(eye[0], eye[3])
    ear = (A + B) / (2.0 * C)
    return ear

def get_face_encodings(image_path):
    if not FACE_RECOGNITION_AVAILABLE:
        return None
    try:
        img = cv2.imread(image_path)
        rgb_img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        face_locations = face_recognition.face_locations(rgb_img)
        if face_locations:
            encodings = face_recognition.face_encodings(rgb_img, face_locations)
            if encodings:
                return encodings[0].tolist()
    except Exception as e:
        print(f"BIOMETRIC ERROR: {str(e)}")
    return None

def verify_liveness(frame, face_rect):
    if not DLIB_AVAILABLE or predictor is None:
        return True
    try:
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        shape = predictor(gray, face_rect)
        landmarks = np.array([[p.x, p.y] for p in shape.parts()])
        leftEye = landmarks[36:42]
        rightEye = landmarks[42:48]
        leftEAR = calculate_ear(leftEye)
        rightEAR = calculate_ear(rightEye)
        ear = (leftEAR + rightEAR) / 2.0
        return ear > EYE_AR_THRESH
    except Exception as e:
        print(f"Liveness verification failed: {e}")
        return True

def recognize_face_at_location(rgb_frame, face_location, known_encodings, known_ids):
    if not FACE_RECOGNITION_AVAILABLE:
        return None
    if not known_encodings:
        return None
    try:
        encodings = face_recognition.face_encodings(rgb_frame, [face_location])
        if not encodings:
            return None
        face_encoding = encodings[0]
        matches = face_recognition.compare_faces(known_encodings, face_encoding, tolerance=0.5)
        if True in matches:
            return known_ids[matches.index(True)]
    except Exception as e:
        print(f"Face recognition error: {e}")
    return None
