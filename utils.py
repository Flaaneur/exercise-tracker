import csv
import cv2
import os
import numpy as np
import mediapipe as mp
from PIL import ImageFont, ImageDraw, Image

def calculate_angle(a, b, c):
    """Calculate the angle at point b given three points a, b, and c."""
    a = np.array(a)  # Shoulder
    b = np.array(b)  # Elbow
    c = np.array(c)  # Wrist

    ba = a - b
    bc = c - b

    cosine_angle = np.dot(ba, bc) / (np.linalg.norm(ba) * np.linalg.norm(bc))
    angle = np.arccos(np.clip(cosine_angle, -1.0, 1.0))  # Ensure numerical stability

    return np.degrees(angle)

def draw_text_vi(image, text, position, font_path='Roboto-Italic.ttf', font_size=24,
                 text_color=(255, 255, 255), bg_color=(0, 0, 0), padding=10, alpha=128):
    image_pil = Image.fromarray(cv2.cvtColor(image, cv2.COLOR_BGR2RGB)).convert("RGBA")
    overlay = Image.new("RGBA", image_pil.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)

    try:
        font = ImageFont.truetype(font_path, font_size)
    except OSError:
        font = ImageFont.load_default()

    # Calculate text size with bounding box
    bbox = draw.textbbox((0, 0), text, font=font)
    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]

    x, y = position
    bg_box = [x - padding, y - padding, x + text_width + padding, y + text_height + padding]
    
    draw.rectangle(bg_box, fill=bg_color + (alpha,))
    draw.text((x, y), text, font=font, fill=text_color + (255,))

    # Composite the overlay with the original image
    combined = Image.alpha_composite(image_pil, overlay).convert("RGB")
    return cv2.cvtColor(np.array(combined), cv2.COLOR_RGB2BGR)

def is_whole_body_in_frame(mp_pose, landmarks, threshold=0.5):
   # Define left and right side landmarks
    left_landmarks = [
        mp_pose.PoseLandmark.LEFT_SHOULDER,
        mp_pose.PoseLandmark.LEFT_ELBOW,
        mp_pose.PoseLandmark.LEFT_WRIST,
        mp_pose.PoseLandmark.LEFT_HIP,
        mp_pose.PoseLandmark.LEFT_KNEE,
        mp_pose.PoseLandmark.LEFT_ANKLE,
    ]
    right_landmarks = [
        mp_pose.PoseLandmark.RIGHT_SHOULDER,
        mp_pose.PoseLandmark.RIGHT_ELBOW,
        mp_pose.PoseLandmark.RIGHT_WRIST,
        mp_pose.PoseLandmark.RIGHT_HIP,
        mp_pose.PoseLandmark.RIGHT_KNEE,
        mp_pose.PoseLandmark.RIGHT_ANKLE,
    ]

    def side_ok(landmark_indices):
        for lm in landmark_indices:
            l = landmarks[lm.value]
            if l.visibility < threshold or not (0 <= l.x <= 1) or not (0 <= l.y <= 1):
                return False
        return True

    # Check nose as well
    nose = landmarks[mp_pose.PoseLandmark.NOSE.value]
    nose_ok = nose.visibility > threshold and 0 <= nose.x <= 1 and 0 <= nose.y <= 1

    # Return True if nose and all left OR all right landmarks are visible and in frame
    return nose_ok and (side_ok(left_landmarks) or side_ok(right_landmarks))