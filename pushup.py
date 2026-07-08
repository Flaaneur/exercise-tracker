import cv2, numpy as np, pandas as pd, joblib
import mediapipe as mp
from utils import calculate_angle
from utils import is_whole_body_in_frame

#model       = joblib.load('exercise.pkl')
mp_pose     = mp.solutions.pose
pose        = mp_pose.Pose(static_image_mode=False, model_complexity=1,
                           min_detection_confidence=0.5, min_tracking_confidence=0.5)
#p_draw     = mp.solutions.drawing_utils



def is_pushup_position(landmarks):
    right_shoulder = landmarks[mp_pose.PoseLandmark.RIGHT_SHOULDER.value]

    right_hip = landmarks[mp_pose.PoseLandmark.RIGHT_HIP.value]


    # New: Check if body is horizontal (y values of shoulder and hip are close)
    vertical_diff = abs(right_shoulder.y - right_hip.y)
    is_horizontal = vertical_diff < 0.15  # Adjust this threshold as needed


    return is_horizontal

def process_pushup(frame,width, height,rep_count, rep_started, frame_count, angle_list):

    frame = cv2.resize(frame, (width, height))
    image_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    image_rgb.flags.writeable = False
    results = pose.process(image_rgb)
    image_rgb.flags.writeable = True
    image = cv2.cvtColor(image_rgb, cv2.COLOR_RGB2BGR)
    label = "Push up"
    prob = 0.0

    info = { "rep_count": rep_count,
        "elbow_angle": 0.0,
        "scrim_back": 0.0,
        "push_stage": None,
        "back_stage": None,}


    if results.pose_landmarks:
        # 🎯 Only draw body landmarks (no face/hands)
        essential_connections = [
            (mp_pose.PoseLandmark.LEFT_SHOULDER, mp_pose.PoseLandmark.LEFT_ELBOW),
            (mp_pose.PoseLandmark.LEFT_ELBOW, mp_pose.PoseLandmark.LEFT_WRIST),
            (mp_pose.PoseLandmark.RIGHT_SHOULDER, mp_pose.PoseLandmark.RIGHT_ELBOW),
            (mp_pose.PoseLandmark.RIGHT_ELBOW, mp_pose.PoseLandmark.RIGHT_WRIST),
            (mp_pose.PoseLandmark.LEFT_SHOULDER, mp_pose.PoseLandmark.RIGHT_SHOULDER),
            (mp_pose.PoseLandmark.LEFT_SHOULDER, mp_pose.PoseLandmark.LEFT_HIP),
            (mp_pose.PoseLandmark.RIGHT_SHOULDER, mp_pose.PoseLandmark.RIGHT_HIP),
            (mp_pose.PoseLandmark.LEFT_HIP, mp_pose.PoseLandmark.RIGHT_HIP),
            (mp_pose.PoseLandmark.LEFT_HIP, mp_pose.PoseLandmark.LEFT_KNEE),
            (mp_pose.PoseLandmark.LEFT_KNEE, mp_pose.PoseLandmark.LEFT_ANKLE),
            (mp_pose.PoseLandmark.RIGHT_HIP, mp_pose.PoseLandmark.RIGHT_KNEE),
            (mp_pose.PoseLandmark.RIGHT_KNEE, mp_pose.PoseLandmark.RIGHT_ANKLE),
        ]
        landmarks = results.pose_landmarks.landmark
        h, w, _ = image.shape
        for connection in essential_connections:
            start_idx, end_idx = connection[0].value, connection[1].value
            start_lm = landmarks[start_idx]
            end_lm = landmarks[end_idx]
            start_point = int(start_lm.x * w), int(start_lm.y * h)
            end_point = int(end_lm.x * w), int(end_lm.y * h)
            cv2.line(image, start_point, end_point, (245, 117, 66), 2)
            cv2.circle(image, start_point, 4, (245, 66, 230), -1)
            cv2.circle(image, end_point, 4, (245, 66, 230), -1)

        # Prediction
        #columns = [f'{coord}_{l}' for l in range(33) for coord in ['x', 'y', 'z', 'vis']]
        #pose_row = list(np.array([[l.x, l.y, l.z, l.visibility] for l in landmarks]).flatten())
        #X = pd.DataFrame([pose_row], columns=columns)

        #if frame_count % predict_every_n == 0:
        #    label = model.predict(X)[0]
        #    prob = model.predict_proba(X)[0][np.argmax(model.predict_proba(X)[0])]
        #frame_count += 1

        #cv2.putText(image, f'{label} ({prob:.2f})', (500, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2, cv2.LINE_AA)

        if label == "Push up":
            shoulder = [landmarks[mp_pose.PoseLandmark.RIGHT_SHOULDER.value].x,
                        landmarks[mp_pose.PoseLandmark.RIGHT_SHOULDER.value].y]
            elbow = [landmarks[mp_pose.PoseLandmark.RIGHT_ELBOW.value].x,
                     landmarks[mp_pose.PoseLandmark.RIGHT_ELBOW.value].y]
            wrist = [landmarks[mp_pose.PoseLandmark.RIGHT_WRIST.value].x,
                     landmarks[mp_pose.PoseLandmark.RIGHT_WRIST.value].y]
            hip = [landmarks[mp_pose.PoseLandmark.RIGHT_HIP.value].x,
                   landmarks[mp_pose.PoseLandmark.RIGHT_HIP.value].y]
            knee = [landmarks[mp_pose.PoseLandmark.RIGHT_KNEE.value].x,
                    landmarks[mp_pose.PoseLandmark.RIGHT_KNEE.value].y]

            elbow_angle = calculate_angle(shoulder, elbow, wrist)
            scrim_back = calculate_angle(shoulder, hip, knee)
            # Check if in pushup position
            ispushup = is_pushup_position(landmarks)
            whole_body_in_frame = is_whole_body_in_frame(mp_pose,landmarks)

            # Append angles to tracking list
            angle_list.extend([elbow_angle, scrim_back])

            # Determine push-up stage based on elbow angle
            if elbow_angle > 120:
                push_stage = "Đẩy lên"
            elif elbow_angle < 120:
                push_stage = "Hạ xuống"
            else:
                push_stage = "Chưa đủ độ sâu"

            # Determine back posture quality
            if 150 <= scrim_back <= 180:
                back_stage = "Lưng thẳng"
            else:
                back_stage = "Lưng cong - Hãy giữ lưng thẳng"

            # Only count a rep if form is correct
            correct_form = back_stage == "Lưng thẳng"

            # Repetition logic
            if push_stage == "Hạ xuống" and correct_form and ispushup and whole_body_in_frame :
                rep_started = True
            elif push_stage == "Đẩy lên" and rep_started and correct_form and ispushup and whole_body_in_frame:
                rep_count += 1
                rep_started = False
            # Thay thế cv2.putText bằng Pillow để vẽ chữ tiếng Việt
            #image = draw_text_vi(image, f'Tư thế lưng: {back_stage}', (10, 10), font_size=24, bg_color=(0, 0, 255))
            #image = draw_text_vi(image, f'Tư thế tay: {push_stage}', (10, 59), font_size=24, bg_color=(0, 0, 255))
            #image = draw_text_vi(image, f'Góc Khuỷu tay: {int(elbow_angle)}', (10, 59+47), font_size=24, bg_color=(255, 255, 0))
            #image = draw_text_vi(image, f'Góc lưng: {int(scrim_back)}', (10, 59+47+45), font_size=24, bg_color=(255, 255, 0))
            cv2.putText(image, f'Reps: {rep_count}', (10, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 255), 2)

            # Vẽ góc lên các điểm
            cv2.putText(image, str(int(elbow_angle)), tuple(np.multiply(elbow, [640, 480]).astype(int)),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 2)
            cv2.putText(image, str(int(scrim_back)), tuple(np.multiply(hip, [640, 480]).astype(int)),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 2)
            info = {"push_stage": push_stage,"back_stage": back_stage,"elbow_angle": elbow_angle, "scrim_back": scrim_back, "rep_count": rep_count,"is_pushup": bool(ispushup), "is_whole_body_in_frame": bool(whole_body_in_frame)}
                    
    
    return image , info, rep_count, rep_started, frame_count, angle_list
        #fps = 1 / (time.time() - start)
        #cv2.putText(image, f'FPS: {int(fps)}', (500, 60), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

