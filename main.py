"""Tkinter window for registering faces and marking attendance."""
import re
import tkinter as tk
from tkinter import messagebox

import cv2

import faces
import storage

SAMPLES_NEEDED = 20


class App:
    def __init__(self, root, camera):
        self.root, self.camera = root, camera
        self.model, self.names = faces.train()
        self.registering, self.count = None, 0

        self.video = tk.Label(root)
        self.video.pack()
        self.name = tk.Entry(root)
        self.name.pack(pady=4)
        tk.Button(root, text="Register this name", command=self.start_register).pack()
        self.status = tk.Label(root, text="Type a name and register, or look at the camera.")
        self.status.pack(pady=6)
        self.update()

    def start_register(self):
        name = self.name.get().strip()
        if not re.fullmatch(r"[A-Za-z0-9 ]{1,30}", name):
            messagebox.showerror("Name", "Use 1 to 30 letters, numbers or spaces.")
            return
        self.registering, self.count = name, 0

    def handle(self, frame):
        found = faces.detect(frame)
        if self.registering:
            if len(found) == 1:
                faces.save_sample(self.registering, found[0][0])
                self.count += 1
                self.status["text"] = f"Saving face {self.count}/{SAMPLES_NEEDED}"
            else:
                self.status["text"] = "Show exactly one face to register."
            if self.count >= SAMPLES_NEEDED:
                self.model, self.names = faces.train()
                self.status["text"] = f"Registered {self.registering}."
                self.registering = None

        for face, (left, top, right, bottom) in found:
            person = None
            if self.model and not self.registering:
                person = faces.identify(self.model, self.names, face)
                if person and storage.mark(person):
                    self.status["text"] = f"Attendance marked: {person}"
            cv2.rectangle(frame, (left, top), (right, bottom), (0, 255, 0), 2)
            cv2.putText(frame, person or "Unknown", (left, max(top - 8, 15)),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)

    def update(self):
        ok, frame = self.camera.read()
        if ok:
            frame = cv2.resize(frame, (640, 480))
            self.handle(frame)
            image = cv2.imencode(".ppm", frame)[1].tobytes()
            self.photo = tk.PhotoImage(data=image, format="PPM")
            self.video["image"] = self.photo
        self.root.after(30, self.update)


def main():
    camera = cv2.VideoCapture(0)
    root = tk.Tk()
    root.title("Face Attendance")
    if not camera.isOpened():
        messagebox.showerror("Camera", "Could not open the webcam.")
        return
    try:
        App(root, camera)
        root.mainloop()
    finally:
        camera.release()


if __name__ == "__main__":
    main()
