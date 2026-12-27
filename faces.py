"""Face detection (Dlib) and recognition (OpenCV LBPH)."""
from pathlib import Path

import cv2
import dlib
import numpy as np

DATA_DIR = Path("data")
SIZE = (160, 160)
# LBPH returns a distance: lower is a closer match. Adjust after trying it.
MATCH_LIMIT = 70

_detector = dlib.get_frontal_face_detector()


def detect(frame):
    """Return (grey_face, box) for every face in a BGR frame."""
    grey = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    found = []
    for rect in _detector(grey):
        left, top = max(rect.left(), 0), max(rect.top(), 0)
        right = min(rect.right(), grey.shape[1])
        bottom = min(rect.bottom(), grey.shape[0])
        if right > left and bottom > top:
            face = cv2.resize(grey[top:bottom, left:right], SIZE)
            found.append((face, (left, top, right, bottom)))
    return found


def save_sample(name, face):
    folder = DATA_DIR / name
    folder.mkdir(parents=True, exist_ok=True)
    number = len(list(folder.glob("*.png")))
    cv2.imwrite(str(folder / f"{number}.png"), face)


def train():
    """Train on saved samples. Returns (model, names) or (None, [])."""
    images, labels, names = [], [], []
    folders = sorted(p for p in DATA_DIR.glob("*") if p.is_dir())
    for folder in folders:
        samples = [cv2.imread(str(p), cv2.IMREAD_GRAYSCALE) for p in folder.glob("*.png")]
        samples = [s for s in samples if s is not None]
        if samples:
            labels += [len(names)] * len(samples)
            images += samples
            names.append(folder.name)
    if not images:
        return None, []
    model = cv2.face.LBPHFaceRecognizer_create()
    model.train(images, np.array(labels))
    return model, names


def identify(model, names, face):
    label, distance = model.predict(face)
    return names[label] if distance <= MATCH_LIMIT else None
