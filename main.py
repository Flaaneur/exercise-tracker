from flask import Flask, render_template, Response, jsonify, request, session
import cv2
from pushup import process_pushup
from squat import process_squat
import uuid
import datetime,time
from pymongo import MongoClient
import numpy as np
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
import mediapipe as mp
from flask import send_from_directory

app = Flask(__name__)
app.secret_key = '123456789'
# Initialize the webcam globally but can be reopened
camera = None
latest_info = {}


# Connect to MongoDB
client = MongoClient("mongodb://localhost:27017")
db = client["gymdb"]
users_collection = db["users"]


def generate_frames(exercise_type):

    #mp_hands = mp.solutions.hands
    #mp_drawing = mp.solutions.drawing_utils
    #hands = mp_hands.Hands(static_image_mode=False, max_num_hands=2, min_detection_confidence=0.5,model_complexity=1)

    global camera, latest_info
    if camera is None or not camera.isOpened():
        camera = cv2.VideoCapture(0)

    width = int(camera.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(camera.get(cv2.CAP_PROP_FRAME_HEIGHT))

    # Keep track of current type
    current_exercise = exercise_type
    previous_exercise = getattr(generate_frames, "previous_exercise", None)

    # Reset info if user switched exercise
    if previous_exercise != current_exercise:
        latest_info = {}  # reset
        generate_frames.previous_exercise = current_exercise  # update tracker
    rep_count = 0
    rep_started = False
    frame_count = 0
    angle_list = []
    prev_stage = None

    while True:
        if camera is None or not camera.isOpened():
            break  # Exit the generator if camera is stopped

        success, frame = camera.read()
        if not success:
            break

        # Apply hand detection — this will also stop camera if needed
        #_, stop_stream = handdetect(mp_hands,hands,mp_drawing,frame)
        #if stop_stream:
        #    print("Stopping video stream due to hand detection.")
        #    try:
        #        requests.get("http://localhost:5000/stop-camera")
        #    except Exception as e:
        #        print("Error calling /stop-camera:", e)
        #    break

        # Continue with exercise processing
        if exercise_type == 'squat':
            annotated, info, rep_count, rep_started, frame_count, angle_list, prev_stage = process_squat(
                frame, width, height, rep_count, rep_started, frame_count, angle_list, prev_stage
            )
        elif exercise_type == 'pushup':
            annotated, info, rep_count, rep_started, frame_count, angle_list = process_pushup(
                frame, width, height, rep_count, rep_started, frame_count, angle_list
            )

        latest_info = info

        # Encode frame
        ret, buffer = cv2.imencode('.jpg', annotated)
        if not ret:
            continue

        frame_bytes = buffer.tobytes()
        yield (
            b'--frame\r\n'
            b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n'
        )
        # Stop hand detection thread when streaming ends
   
    #sout.release()


@app.route('/')
def index():
    return render_template('index.html')

@app.route('/video')
def video():
            
    exercise_type = request.args.get('type', "pushup")
    # Create temp video file here, in request context
    # temp_video = tempfile.NamedTemporaryFile(delete=False, suffix='.mp4', dir=TEMP_VIDEO_FOLDER)
    # temp_video_name = os.path.basename(temp_video.name)
    # temp_video_path = temp_video.name
    # temp_video.close()
    # Store the temp filename in session for later use (safe here)
    #session['temp_video_filename'] = temp_video_name
    return Response(
        generate_frames(exercise_type),
        mimetype='multipart/x-mixed-replace; boundary=frame'
    )

@app.route('/exercise')
def exercise():
    return render_template('exercise.html')

@app.route('/exercise-info')
def exercise_info():
    return jsonify(latest_info)

@app.route('/dashboard')
def dashboard():
    return render_template('dashboard.html')
@app.route('/login')
def login_render():
    return render_template('login.html')
@app.route('/signup')
def signup():
    return render_template('signup.html')
@app.route('/logout')
def logout():
    session.clear()
    return render_template('login.html')

@app.route('/stop-camera')
def stop_camera():
    global camera
    if camera is not None and camera.isOpened():
        camera.release()
        camera = None
        time.sleep(0.5) 
    return ('', 204)


import os

UPLOAD_FOLDER = 'uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

@app.route('/upload-video', methods=['POST'])
def upload_video():
    rep_count = 0
    rep_started = False
    frame_count = 0
    angle_list = []
    prev_stage = None
    exercise_type = request.args.get('type', 'pushup')
    if 'video' not in request.files:
        return jsonify({'error': 'No video file provided'}), 400
    file = request.files['video']
    if file.filename == '':
        return jsonify({'error': 'No selected file'}), 400

    filename = secure_filename(file.filename)
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    file.save(filepath)

    processed_filename = f"processed_{os.path.splitext(filename)[0]}.mp4"
    processed_filepath = os.path.join(app.config['UPLOAD_FOLDER'], processed_filename)

    cap = cv2.VideoCapture(filepath)
    fps =  30
    fourcc = cv2.VideoWriter_fourcc(*'avc1')
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    out = cv2.VideoWriter(processed_filepath, fourcc, fps, (width, height))

    results = []
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        if exercise_type == 'squat':
            annotated, info, rep_count, rep_started, frame_count, angle_list,prev_stage = process_squat(
                frame, width, height, rep_count, rep_started, frame_count, angle_list,prev_stage
            )
        elif exercise_type == 'pushup':
            annotated, info, rep_count, rep_started, frame_count, angle_list  = process_pushup(
                frame, width, height, rep_count, rep_started, frame_count, angle_list 
            )
        # Ensure the frame size matches the VideoWriter's size
        annotated = cv2.resize(annotated,  (width, height))
        out.write(annotated)
        results.append(info)
    cap.release()
    out.release()

    os.remove(filepath)

    return jsonify({
        'results': results,
        'video_url': f'/uploads/{processed_filename}'
    })


@app.route('/uploads/<filename>')
def uploaded_file(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)




@app.route('/create_user', methods=['POST'])
def create_user():
    user_data = request.json
    user = {
        "_id": str(uuid.uuid4()),
        "firstName": user_data.get("first_name"),
        "lastName": user_data.get("last_name"),
        "email": user_data.get("email"),
        "role": user_data.get("role"),
        "password": generate_password_hash(user_data.get("password"))  # Consider hashing the password before storing
    }
    
    result = users_collection.insert_one(user)
    return jsonify({"message": f"User created with ID: {result.inserted_id}"}), 201


@app.route('/login', methods=['POST'])
def login():
    user_data = request.json
    email = user_data.get('email')
    password = user_data.get('password')

    user = users_collection.find_one({"email": email})

    if user and check_password_hash(user['password'], password):
        session['user_id'] = user['_id']
        session['email'] = user['email']
        return jsonify({"message": "Logged in successfully"}), 200
    else:
        return jsonify({"error": "Invalid credentials"}), 401


@app.route('/save-session', methods=['POST'])
def save_session():
    global camera
    if camera is not None and camera.isOpened():
        camera.release()
        camera = None

    if 'user_id' not in session:
        return jsonify({'error': 'Not logged in'}), 401

    data = request.json
    exercise_type = data.get('exercise_type')
    rep_count = data.get('rep_count')
    timestamp = data.get('timestamp')  # Optional, or use datetime.now()
    duration = data.get('duration', 0)  # Optional, default to 0 if not provided


    session_data = {
        'user_id': session['user_id'],
        'exercise_type': exercise_type,
        'rep_count': rep_count,
        'timestamp': timestamp or datetime.datetime.now().isoformat(),
        'duration': duration,
    }


    db['sessions'].insert_one(session_data)

    global latest_info
    latest_info = {}  # reset
    return jsonify({'message': 'Session saved!'})

@app.route('/api/sessions')
def get_sessions():
    if 'user_id' not in session:
        return jsonify({'error': 'Not logged in'}), 401

    user_sessions = list(db['sessions'].find({'user_id': session['user_id']}))
    # Convert ObjectId and datetime to string for JSON serialization
    for s in user_sessions:
        s['_id'] = str(s['_id'])
        if 'timestamp' in s:
            s['timestamp'] = str(s['timestamp'])
    return jsonify(user_sessions)


if __name__ == '__main__':

    try:
        app.run(debug=True)
    finally:
        if camera is not None and camera.isOpened():
            camera.release()
