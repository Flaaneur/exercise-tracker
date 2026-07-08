document.addEventListener('DOMContentLoaded', function() {
    // Get exercise type from URL query parameter
    const urlParams = new URLSearchParams(window.location.search);
    const exerciseType = urlParams.get('type') || 'pushup';
    
    // Set exercise title
    const exerciseTitle = document.getElementById('exercise-title');
    exerciseTitle.textContent = exerciseType.charAt(0).toUpperCase() + exerciseType.slice(1) + ' Exercise';
    
    // Elements
    const videoElement = document.getElementById('webcam');
    const canvasElement = document.getElementById('pose-canvas');
    const repCountElement = document.getElementById('rep-count');
    const formFeedbackElement = document.getElementById('form-feedback');
    const feedbackTextElement = document.getElementById('feedback-text');
    
    // Buttons
    const startButton = document.getElementById('start-button');
    const stopButton = document.getElementById('stop-button');
    const resetButton = document.getElementById('reset-button');
    const submitButton = document.getElementById('submit-button');
    
    // Success modal elements
    const successModal = new bootstrap.Modal(document.getElementById('success-modal'));
    const modalRepCount = document.getElementById('modal-rep-count');
    const modalFormScore = document.getElementById('modal-form-score');
    
    // State
    let repCount = 0;
    let isActive = false;
    let simulationInterval;
    let repState = 'up'; // 'up' or 'down'
    
    // Demo feedback messages
    const pushupFeedback = [
        { message: "Keep your back straight", type: "warning" },
        { message: "Lower your chest closer to the ground", type: "warning" },
        { message: "Don't let your elbows flare out too wide", type: "warning" },
        { message: "Great form!", type: "success" },
        { message: "Maintain your pace", type: "success" }
    ];
    
    const squatFeedback = [
        { message: "Keep your knees in line with your toes", type: "warning" },
        { message: "Lower your hips more for a deeper squat", type: "warning" },
        { message: "Keep your chest up", type: "warning" },
        { message: "Good depth!", type: "success" },
        { message: "Keep your weight in your heels", type: "success" }
    ];
    
    // Initialize demo rep counter
    function startDemo() {
        isActive = true;
        repCount = 0;
        repCountElement.textContent = '0';
        
        // Toggle button states
        startButton.disabled = true;
        stopButton.disabled = false;
        resetButton.disabled = true;
        
        // Create a demo simulation
        simulationInterval = setInterval(() => {
            if (isActive) {
                // Simulate rep counting with random timing
                const randomDelay = 2000 + Math.random() * 1000;
                
                setTimeout(() => {
                    if (!isActive) return;
                    
                    if (repState === 'up') {
                        // Going down
                        repState = 'down';
                        
                        // Show random form feedback occasionally
                        if (Math.random() > 0.7) {
                            showFormFeedback(exerciseType);
                        }
                    } else {
                        // Coming up - count the rep
                        repState = 'up';
                        repCount++;
                        repCountElement.textContent = repCount.toString();
                        
                        // Enable submit after a few reps
                        if (repCount >= 3) {
                            submitButton.disabled = false;
                        }
                        
                        // Clear feedback sometimes
                        if (Math.random() > 0.5) {
                            formFeedbackElement.style.display = 'none';
                        }
                    }
                }, randomDelay);
            }
        }, 1500);
    }
    
    function stopDemo() {
        isActive = false;
        clearInterval(simulationInterval);
        
        // Toggle button states
        startButton.disabled = false;
        stopButton.disabled = true;
        resetButton.disabled = false;
    }
    
    function resetDemo() {
        repCount = 0;
        repCountElement.textContent = '0';
        formFeedbackElement.style.display = 'none';
        submitButton.disabled = true;
    }
    
    function showFormFeedback(type) {
        const feedbackList = type === 'pushup' ? pushupFeedback : squatFeedback;
        const randomFeedback = feedbackList[Math.floor(Math.random() * feedbackList.length)];
        
        feedbackTextElement.textContent = randomFeedback.message;
        formFeedbackElement.className = 'form-feedback';
        formFeedbackElement.classList.add(randomFeedback.type);
        formFeedbackElement.style.display = 'block';
    }
    
    function showSuccessModal() {
        // Calculate a random form score between 65-95%
        const formScore = Math.floor(65 + Math.random() * 30);
        
        modalRepCount.textContent = repCount;
        modalFormScore.textContent = formScore + '%';
        
        // Show the success modal
        successModal.show();
    }
    
    // Event Listeners
    startButton.addEventListener('click', startDemo);
    stopButton.addEventListener('click', stopDemo);
    resetButton.addEventListener('click', resetDemo);
    submitButton.addEventListener('click', function() {
        stopDemo();
        showSuccessModal();
    });
    
    // Simulate camera interaction for the demo
    function simulateCamera() {
        const ctx = canvasElement.getContext('2d');
        canvasElement.width = videoElement.offsetWidth;
        canvasElement.height = videoElement.offsetHeight;
        
        // Draw a black background
        ctx.fillStyle = '#343a40';
        ctx.fillRect(0, 0, canvasElement.width, canvasElement.height);
        
        // Draw a simplified stick figure
        if (isActive) {
            // Simulate figure based on rep state
            drawStickFigure(ctx, canvasElement.width, canvasElement.height, repState, exerciseType);
        }
        
        // Continue simulation
        requestAnimationFrame(simulateCamera);
    }
    
    function drawStickFigure(ctx, width, height, state, type) {
        const centerX = width / 2;
        const startY = height / 2;
        
        ctx.strokeStyle = 'rgba(255, 255, 255, 0.8)';
        ctx.lineWidth = 4;
        
        if (type === 'pushup') {
            // Simulate push-up stick figure
            if (state === 'up') {
                // Push-up up position
                ctx.beginPath();
                // Head
                ctx.arc(centerX - 60, startY, 20, 0, Math.PI * 2);
                // Body
                ctx.moveTo(centerX - 60, startY + 20);
                ctx.lineTo(centerX + 60, startY + 20);
                // Arms
                ctx.moveTo(centerX - 30, startY + 20);
                ctx.lineTo(centerX - 30, startY + 60);
                ctx.moveTo(centerX + 30, startY + 20);
                ctx.lineTo(centerX + 30, startY + 60);
                // Legs
                ctx.moveTo(centerX + 60, startY + 20);
                ctx.lineTo(centerX + 100, startY + 20);
                ctx.stroke();
            } else {
                // Push-up down position
                ctx.beginPath();
                // Head
                ctx.arc(centerX - 60, startY + 30, 20, 0, Math.PI * 2);
                // Body
                ctx.moveTo(centerX - 60, startY + 50);
                ctx.lineTo(centerX + 60, startY + 30);
                // Arms (bent)
                ctx.moveTo(centerX - 30, startY + 40);
                ctx.lineTo(centerX - 40, startY + 80);
                ctx.moveTo(centerX + 30, startY + 35);
                ctx.lineTo(centerX + 40, startY + 75);
                // Legs
                ctx.moveTo(centerX + 60, startY + 30);
                ctx.lineTo(centerX + 100, startY + 30);
                ctx.stroke();
            }
        } else {
            // Simulate squat stick figure
            if (state === 'up') {
                // Squat standing position
                ctx.beginPath();
                // Head
                ctx.arc(centerX, startY - 70, 20, 0, Math.PI * 2);
                // Body
                ctx.moveTo(centerX, startY - 50);
                ctx.lineTo(centerX, startY + 20);
                // Arms
                ctx.moveTo(centerX, startY - 30);
                ctx.lineTo(centerX - 40, startY - 20);
                ctx.moveTo(centerX, startY - 30);
                ctx.lineTo(centerX + 40, startY - 20);
                // Legs
                ctx.moveTo(centerX, startY + 20);
                ctx.lineTo(centerX - 30, startY + 80);
                ctx.moveTo(centerX, startY + 20);
                ctx.lineTo(centerX + 30, startY + 80);
                ctx.stroke();
            } else {
                // Squat down position
                ctx.beginPath();
                // Head
                ctx.arc(centerX, startY - 40, 20, 0, Math.PI * 2);
                // Body
                ctx.moveTo(centerX, startY - 20);
                ctx.lineTo(centerX, startY + 10);
                // Arms
                ctx.moveTo(centerX, startY - 10);
                ctx.lineTo(centerX - 50, startY);
                ctx.moveTo(centerX, startY - 10);
                ctx.lineTo(centerX + 50, startY);
                // Legs (bent)
                ctx.moveTo(centerX, startY + 10);
                ctx.lineTo(centerX - 40, startY + 30);
                ctx.lineTo(centerX - 50, startY + 70);
                ctx.moveTo(centerX, startY + 10);
                ctx.lineTo(centerX + 40, startY + 30);
                ctx.lineTo(centerX + 50, startY + 70);
                ctx.stroke();
            }
        }
    }
    
    // Start the simulation
    simulateCamera();
    
    // Handle video upload
    const uploadContainer = document.getElementById('upload-container');
    const fileInput = document.getElementById('file-input');
    const videoPreviewContainer = document.getElementById('video-preview-container');
    const uploadedVideo = document.getElementById('uploaded-video');
    const processVideoButton = document.getElementById('process-video-button');
    
    uploadContainer.addEventListener('click', () => {
        fileInput.click();
    });
    
    uploadContainer.addEventListener('dragover', (e) => {
        e.preventDefault();
        uploadContainer.style.borderColor = '#007bff';
    });
    
    uploadContainer.addEventListener('dragleave', () => {
        uploadContainer.style.borderColor = '#6c757d';
    });
    
    uploadContainer.addEventListener('drop', (e) => {
        e.preventDefault();
        uploadContainer.style.borderColor = '#6c757d';
        
        if (e.dataTransfer.files.length) {
            handleFile(e.dataTransfer.files[0]);
        }
    });
    
    fileInput.addEventListener('change', () => {
        if (fileInput.files.length) {
            handleFile(fileInput.files[0]);
        }
    });
    
    function handleFile(file) {
        if (file.type.startsWith('video/')) {
            // Display the uploaded video
            uploadedVideo.src = URL.createObjectURL(file);
            uploadContainer.style.display = 'none';
            videoPreviewContainer.style.display = 'block';
        } else {
            alert('Please upload a video file.');
        }
    }
    
    processVideoButton.addEventListener('click', () => {
        // Simulate video processing
        processVideoButton.disabled = true;
        processVideoButton.innerHTML = '<i class="fas fa-spinner fa-spin me-2"></i>Processing...';
        
        // Simulate processing time
        setTimeout(() => {
            repCount = Math.floor(10 + Math.random() * 10); // Random rep count between 10-20
            modalRepCount.textContent = repCount;
            modalFormScore.textContent = Math.floor(70 + Math.random() * 20) + '%'; // Random score between 70-90%
            
            // Show success modal
            successModal.show();
            
            // Reset the upload form
            processVideoButton.disabled = false;
            processVideoButton.innerHTML = '<i class="fas fa-play me-2"></i>Process Video';
        }, 3000);
    });
});