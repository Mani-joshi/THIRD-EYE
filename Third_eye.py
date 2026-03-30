import cv2
import mediapipe as mp
import time
import tkinter as tk
from tkinter import messagebox

# Initialize MediaPipe Face Mesh
mp_face_mesh = mp.solutions.face_mesh
face_mesh = mp_face_mesh.FaceMesh(min_detection_confidence=0.5, min_tracking_confidence=0.5)

# Initialize Tkinter GUI
root = tk.Tk()
root.title("Timing Counter with Head Tracking")

# Global variables
is_tracking = False
is_paused = False
start_time = 0
elapsed_time = 0
reset_flag = False

# Function to detect head position, blink, and tilt
def detect_head_position(image):
    global is_tracking, is_paused, start_time, elapsed_time, reset_flag

    # Convert the image to RGB
    image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)

    # Process the image with MediaPipe Face Mesh
    results = face_mesh.process(image_rgb)

    # Check if a face is detected
    if results.multi_face_landmarks:
        for face_landmarks in results.multi_face_landmarks:
            # Get head position (using nose tip landmark)
            nose_tip = face_landmarks.landmark[4]  # Landmark 4 is the nose tip
            nose_x, nose_y = int(nose_tip.x * image.shape[1]), int(nose_tip.y * image.shape[0])

            # Check if head is tilted (using ear landmarks)
            left_ear = face_landmarks.landmark[234]  # Left ear landmark
            right_ear = face_landmarks.landmark[454]  # Right ear landmark
            head_tilt = abs(left_ear.y - right_ear.y)

            # Check if the user is blinking (using eye landmarks)
            left_eye = face_landmarks.landmark[33]  # Left eye landmark
            right_eye = face_landmarks.landmark[263]  # Right eye landmark
            blink = abs(left_eye.y - right_eye.y)

            # Pause timer if head is tilted for too long
            if head_tilt > 0.1:  # Adjust threshold as needed
                is_paused = True
                messagebox.showinfo("Paused", "Head tilted for too long. Timer paused.")
            else:
                is_paused = False

            # Pause timer if user is not blinking (not human)
            if blink < 0.02:  # Adjust threshold as needed
                is_paused = True
                messagebox.showinfo("Paused", "Blink not detected. Timer paused.")
            else:
                is_paused = False

            # Draw landmarks on the image (for visualization)
            for landmark in face_landmarks.landmark:
                x, y = int(landmark.x * image.shape[1]), int(landmark.y * image.shape[0])
                cv2.circle(image, (x, y), 1, (0, 255, 0), -1)

    else:
        # No face detected, pause the timer
        is_paused = True

    return image

# Function to start tracking
def start_tracking():
    global is_tracking, start_time, elapsed_time, reset_flag
    is_tracking = True
    reset_flag = False
    start_time = time.time() - elapsed_time

# Function to pause tracking
def pause_tracking():
    global is_tracking, is_paused, elapsed_time
    is_tracking = False
    is_paused = True
    elapsed_time = time.time() - start_time

# Function to reset tracking
def reset_tracking():
    global is_tracking, is_paused, elapsed_time, reset_flag
    is_tracking = False
    is_paused = False
    elapsed_time = 0
    reset_flag = True

# Function to update the timer display
def update_timer():
    global is_tracking, is_paused, start_time, elapsed_time, reset_flag

    if is_tracking and not is_paused:
        elapsed_time = time.time() - start_time
    elif reset_flag:
        elapsed_time = 0

    # Format the elapsed time
    minutes, seconds = divmod(int(elapsed_time), 60)
    #timer_label.config(text=f"{minutes:02}:{seconds:02}")

    # Schedule the next update
    root.after(1000, update_timer)

# Function to start the webcam and tracking
def start_webcam():
    cap = cv2.VideoCapture(0)

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        # Detect head position and update the frame
        frame = detect_head_position(frame)

        # Display the frame
        cv2.imshow("Timing Counter", frame)

        # Exit on 'q' key press
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    # Release the webcam and close OpenCV windows
    cap.release()
    cv2.destroyAllWindows()

# # Create GUI elements
# timer_label = tk.Label(root, text="00:00", font=("Arial", 24))
# timer_label.pack(pady=20)

# start_button = tk.Button(root, text="Start", command=start_tracking)
# start_button.pack(pady=10)

# pause_button = tk.Button(root, text="Pause", command=pause_tracking)
# pause_button.pack(pady=10)

# reset_button = tk.Button(root, text="Reset", command=reset_tracking)
# reset_button.pack(pady=10)

# webcam_button = tk.Button(root, text="Start Webcam", command=start_webcam)
# webcam_button.pack(pady=10)

# Start the timer update loop
# update_timer()

# Run the Tkinter main loop
# root.mainloop()