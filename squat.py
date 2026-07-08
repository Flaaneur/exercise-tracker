import cv2
import numpy as np
import mediapipe as mp
from utils import calculate_angle

from utils import is_whole_body_in_frame

mp_pose     = mp.solutions.pose
pose        = mp_pose.Pose(static_image_mode=False, model_complexity=1,
                           min_detection_confidence=0.5, min_tracking_confidence=0.5)
mp_draw     = mp.solutions.drawing_utils



# Initialize Mediapipe pose
mp_pose = mp.solutions.pose
pose = mp_pose.Pose(static_image_mode=False,
                    model_complexity=1,
                    min_detection_confidence=0.5,
                    min_tracking_confidence=0.5)

def is_squat_position(landmarks):
    # Get right side landmarks
    right_shoulder = landmarks[mp_pose.PoseLandmark.RIGHT_SHOULDER.value]
    right_hip = landmarks[mp_pose.PoseLandmark.RIGHT_HIP.value]
    right_knee = landmarks[mp_pose.PoseLandmark.RIGHT_KNEE.value]
    right_ankle = landmarks[mp_pose.PoseLandmark.RIGHT_ANKLE.value]

    # Check vertical alignment (x values should be close)
    shoulder_hip_x_diff = abs(right_shoulder.x - right_hip.x)
    hip_knee_x_diff = abs(right_hip.x - right_knee.x)
    knee_ankle_x_diff = abs(right_knee.x - right_ankle.x)
    vertical_aligned = (
        shoulder_hip_x_diff < 0.08 and
        hip_knee_x_diff < 0.08 and
        knee_ankle_x_diff < 0.08
    )

    # Check if body is upright (shoulder above hip, hip above knee, knee above ankle)
    upright = (
        right_shoulder.y < right_hip.y < right_knee.y < right_ankle.y
    )

    # Optionally, check if legs are almost straight (knee angle close to 180)
    # You can use your calculate_angle function if needed

    return vertical_aligned and upright

def process_squat(frame, width, height, rep_count, rep_started, frame_count, angle_list, prev_stage=None):
    frame = cv2.resize(frame, (width, height))
    image_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    image_rgb.flags.writeable = False
    results = pose.process(image_rgb)
    image_rgb.flags.writeable = True
    image = cv2.cvtColor(image_rgb, cv2.COLOR_RGB2BGR)

    info = {
        "rep_count": rep_count,
        "knee_angle": 0.0,
        "hip_angle": 0.0,
        "squat_stage": None,
        "knee_not_over_toe": False,
        "squat_too_deep": False,
    }

    squat_stage = "up"  # Default
    squat_too_deep_flag = False
    knee_not_over_toe = False

    if results.pose_landmarks:
        mp_draw.draw_landmarks(image, results.pose_landmarks, mp_pose.POSE_CONNECTIONS)
        landmarks = results.pose_landmarks.landmark

        hip = [landmarks[mp_pose.PoseLandmark.RIGHT_HIP.value].x,
               landmarks[mp_pose.PoseLandmark.RIGHT_HIP.value].y]
        knee = [landmarks[mp_pose.PoseLandmark.RIGHT_KNEE.value].x,
                landmarks[mp_pose.PoseLandmark.RIGHT_KNEE.value].y]
        ankle = [landmarks[mp_pose.PoseLandmark.RIGHT_ANKLE.value].x,
                 landmarks[mp_pose.PoseLandmark.RIGHT_ANKLE.value].y]
        shoulder = [landmarks[mp_pose.PoseLandmark.RIGHT_SHOULDER.value].x,
                    landmarks[mp_pose.PoseLandmark.RIGHT_SHOULDER.value].y]

        knee_angle = calculate_angle(hip, knee, ankle)
        hip_angle = calculate_angle(shoulder, hip, knee)
        angle_list.extend([knee_angle, hip_angle])
        
        is_squat = is_squat_position(landmarks)
        whole_body_in_frame = is_whole_body_in_frame(mp_pose,landmarks)
        # Draw angles
        cv2.putText(image, f'Knee: {int(knee_angle)}',
                    tuple(np.multiply(knee, [width, height]).astype(int)),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2)
        cv2.putText(image, f'Hip: {int(hip_angle)}',
                    tuple(np.multiply(hip, [width, height]).astype(int)),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2)

        # Knee over toe check
        if knee[0] <= ankle[0] or abs(knee[0] - ankle[0]) < 0.05:
            knee_not_over_toe = True
            cv2.putText(image, 'Knee Behind/Slightly Ahead (Good)', (50, 100),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 3)
        else:
            knee_not_over_toe = False
            cv2.putText(image, 'Knee Too Far Ahead!', (50, 100),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 3)

        # Squat too deep check
        squat_too_deep_flag = False
        if knee_angle < 45:
            cv2.putText(image, 'Squat too deep!', (50, 150),
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 3)
            squat_too_deep_flag = True
        else:
            squat_too_deep_flag = False


        # Squat detection thresholds
        down_hip_angle = 139
        down_knee_angle = 120
        up_hip_angle = 140
        up_knee_angle = 140

        # Squat detection logic
        if prev_stage is None:
            squat_stage = "up"
        elif prev_stage == "up":
            if 45 <= hip_angle <= down_hip_angle and 45 <= knee_angle <= down_knee_angle:
                squat_stage = "down"
            else:
                squat_stage = "up"
        elif prev_stage == "down":
            if hip_angle >= up_hip_angle and knee_angle >= up_knee_angle:
                squat_stage = "up"
            else:
                squat_stage = "down"
        else:
            squat_stage = prev_stage

        # Rep counting: Only count if squat was clean (not too deep, knee not over toe)
        if prev_stage == "down" and squat_stage == "up" and is_squat:
            if knee_not_over_toe and not squat_too_deep_flag :
                rep_count += 1

        # Draw squat stage
        if squat_stage == "down":
            cv2.putText(image, 'Squatting', (30, 50),
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 3)
        elif squat_stage == "up":
            cv2.putText(image, 'Standing', (30, 50),
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 3)

        info.update({
            "knee_angle": knee_angle,
            "hip_angle": hip_angle,
            "squat_stage": squat_stage,
            "rep_count": rep_count,
            "knee_not_over_toe": knee_not_over_toe,
            "squat_too_deep": bool(squat_too_deep_flag),
            "is_squat": bool(is_squat),
            "is_whole_body_in_frame": bool(whole_body_in_frame)
        })

    # Draw rep count
    cv2.putText(image, f'Squats: {rep_count}', (30, height - 30),
                cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 255), 2)

    frame_count += 1
    return image, info, rep_count, rep_started, frame_count, angle_list, squat_stage