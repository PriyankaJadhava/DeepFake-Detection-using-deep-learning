import cv2
import numpy as np
from tensorflow.keras.models import load_model
from efficientnet.tfkeras import preprocess_input

# Load your trained model
model_path = 'best_model.h5'
loaded_model = load_model(model_path)

input_size = 128  # adjust if different

def preprocess_frame(frame):
    img = cv2.resize(frame, (input_size, input_size))
    img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    img = preprocess_input(img)
    img = np.expand_dims(img, axis=0)
    return img

def process_video(src, out):
    cap = cv2.VideoCapture(src)
    if not cap.isOpened():
        return "Error: Cannot open video."

    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    fps = int(cap.get(cv2.CAP_PROP_FPS))
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    writer = cv2.VideoWriter(out, fourcc, fps, (width, height))

    final_label = "Unknown"

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        processed = preprocess_frame(frame)
        prediction = loaded_model.predict(processed)[0][0]

        prob = float(prediction) * 100

        if prob >= 50:
            label = "Real (100%)"
            color = (0, 255, 0)
        else:
            label = f"Fake ({round(100 - prob)}%)"
            color = (0, 0, 255)

        # Example bounding box (central region)
        h, w, _ = frame.shape
        x1, y1, x2, y2 = int(w*0.2), int(h*0.2), int(w*0.8), int(h*0.8)

        cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
        cv2.putText(frame, label, (x1, y1 - 10),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, color, 2)

        writer.write(frame)
        final_label = label

    cap.release()
    writer.release()

    return final_label
