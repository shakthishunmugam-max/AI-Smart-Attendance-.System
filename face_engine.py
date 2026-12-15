import os, cv2, numpy as np
from database import get_db

DATA_DIR = "face_data"
MODEL_FILE = os.path.join(DATA_DIR, "face_model.yml")
CASCADE_FILE = cv2.data.haarcascades + "haarcascade_frontalface_default.xml"

def _recognizer():
    if not hasattr(cv2, "face"):
        raise RuntimeError("OpenCV face module missing. Install opencv-contrib-python.")
    return cv2.face.LBPHFaceRecognizer_create()

def capture_face_samples(student_id, upload_folder, samples=15):
    os.makedirs(DATA_DIR, exist_ok=True)
    os.makedirs(upload_folder, exist_ok=True)
    camera = cv2.VideoCapture(0)
    if not camera.isOpened():
        return False
    detector = cv2.CascadeClassifier(CASCADE_FILE)
    count = 0
    try:
        while count < samples:
            ok, frame = camera.read()
            if not ok: break
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            faces = detector.detectMultiScale(gray, 1.2, 5, minSize=(80,80))
            for (x,y,w,h) in faces:
                face = cv2.resize(gray[y:y+h, x:x+w], (200,200))
                cv2.imwrite(os.path.join(DATA_DIR, f"user.{student_id}.{count}.jpg"), face)
                count += 1
                if count >= samples: break
            cv2.imshow("Register face - look at camera (press q to stop)", frame)
            if cv2.waitKey(1) & 0xFF == ord("q"): break
    finally:
        camera.release()
        cv2.destroyAllWindows()
    return count >= 5

def train_model():
    if not hasattr(cv2, "face"):
        return False, "Install opencv-contrib-python to enable face recognition."
    images, labels = [], []
    if not os.path.isdir(DATA_DIR):
        return False, "No face samples found. Register students first."
    for filename in os.listdir(DATA_DIR):
        if not filename.endswith(".jpg"): continue
        try:
            label = int(filename.split(".")[1])
            image = cv2.imread(os.path.join(DATA_DIR, filename), cv2.IMREAD_GRAYSCALE)
            if image is not None:
                images.append(cv2.resize(image, (200,200)))
                labels.append(label)
        except (ValueError, IndexError):
            continue
    if not images:
        return False, "No valid face samples found."
    model = _recognizer()
    model.train(images, np.array(labels, dtype=np.int32))
    os.makedirs(DATA_DIR, exist_ok=True)
    model.save(MODEL_FILE)
    return True, f"Face model trained with {len(images)} images."

def predict_face(image_path, threshold=65):
    if not os.path.exists(MODEL_FILE):
        return None, None, "Model not trained. Register students and train the model."
    image = cv2.imread(image_path)
    if image is None:
        return None, None, "Could not read the uploaded image."
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    detector = cv2.CascadeClassifier(CASCADE_FILE)
    faces = detector.detectMultiScale(gray, 1.2, 5, minSize=(80,80))
    if len(faces) == 0:
        return None, None, "No face detected. Use a clear, front-facing photo."
    model = _recognizer()
    model.read(MODEL_FILE)
    x,y,w,h = max(faces, key=lambda r:r[2]*r[3])
    face = cv2.resize(gray[y:y+h, x:x+w], (200,200))
    label, confidence = model.predict(face)
    if confidence > threshold:
        return None, confidence, "Face not recognized. Try better lighting or register again."
    db = get_db()
    student = db.execute("SELECT id FROM students WHERE id=?", (int(label),)).fetchone()
    db.close()
    if not student:
        return None, confidence, "Recognized face does not match a registered student."
    return int(label), confidence, f"Recognition distance: {confidence:.1f}"
