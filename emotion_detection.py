import os 
import cv2
import numpy as np
import tensorflow as tf

# try:
#     from tensorflow.keras.models import load_model
# except ImportError:
#     from keras.models import load_model

# FILE PATHS --------------------------------    
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CASCADE_PATH = os.path.join(BASE_DIR, 'haarcascade_frontalface_default.xml')
MODEL_PATH = os.path.join(BASE_DIR, 'emotion_model.hdf5')

# FACE DETECTION ----------------------------
face_cascade = cv2.CascadeClassifier(CASCADE_PATH)
if face_cascade.empty():
    raise FileNotFoundError(
        f"Could not load Haar Cascade file: \n{CASCADE_PATH}"
    )
    
# EMOTION MODEL ----------------------------
try:
    # Try loading with tf.keras first (more compatible)
    emotion_model = tf.keras.models.load_model(MODEL_PATH, compile=False)
    # Recompile with current API
    emotion_model.compile(optimizer='adam', loss='categorical_crossentropy', metrics=['accuracy'])
except Exception as e:
    try:
        # Fallback to keras load_model with compile=False
        emotion_model = load_model(MODEL_PATH, compile=False)
        emotion_model.compile(optimizer='adam', loss='categorical_crossentropy', metrics=['accuracy'])
    except Exception as e2:
        raise RuntimeError(
            f"Could not load emotion model file: \n{MODEL_PATH}\n"
            f"Error: {str(e)}\nFallback error: {str(e2)}"
        )

# EMOTION LABELS ---------------------------
emotion_labels = ['Angry', 'Disgust', 'Fear', 'Happy', 'Sad', 'Surprise', 'Neutral']

# VIDEO CAPTURE ---------------------------
cap  = cv2.VideoCapture(0)

if not cap.isOpened():
    cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
    
if not cap.isOpened():              
    raise RuntimeError("Could not open webcam.")

print("Emotion detection started.")
print("Press 'q' to quit.")

# MAIN LOOP --------------------------------
while True:
    ret, frame = cap.read()
    
    if not ret:
        print("Failed to read from webcam.")
        break
    
    frame =cv2.flip(frame, 1)
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    
    faces = face_cascade.detectMultiScale(
        gray,
        scaleFactor=1.3,
        minNeighbors=5,
        minSize=(30, 30)
    )
    
    for (x, y, w, h) in faces:
        roi_gray = gray[y:y+h, x:x+w]
        try:
            roi_gray = cv2.resize(roi_gray, (64, 64))
        except Exception:
            continue
        
        roi_gray = roi_gray.astype('float32') / 255.0
        roi_gray = np.expand_dims(roi_gray, axis=-1)
        roi_gray = np.expand_dims(roi_gray, axis=0)
        
        prediction = emotion_model.predict(roi_gray, verbose=0)
        max_index = int(np.argmax(prediction))
        emotion = emotion_labels[max_index]
        
        cv2.rectangle(frame, (x, y), (x+w, y+h), (255, 0, 0), 2)
        cv2.putText(
            frame,
            emotion, 
            (x, y-10),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.9,
            (255, 0, 0),
            2
        )
    
    cv2.imshow('Emotion detection', frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break
    
cap.release()
cv2.destroyAllWindows() 