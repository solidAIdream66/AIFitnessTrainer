# AI Fitness Trainer

An AI-powered personal fitness assistant that uses human pose estimation (powered by Detectron2) to automatically track exercise reps, monitor workout states (e.g., UP/DOWN), and provide real-time form feedback.

Currently supported exercises:
- **Pushups** (Evaluates back straightness and tracks elbow angles)
- **Squats** (Evaluates squat depth and knee angles)

## Project Structure

The project is built using a highly modular Object-Oriented structure so that new exercises can easily be added without modifying the core video processing loop.

```text
AIFitnessTrainer/
├── core/
│   ├── base_exercise.py        # Contains `BaseExercise` (math logic & geometry helpers)
│   └── trainer_assistant.py    # Contains `PersonalTrainerAI` (UI & video loop manager)
├── exercises/
│   ├── pushup.py               # Contains `PushupExercise` (Pushup posture/rep logic)
│   └── squat.py                # Contains `SquatExercise` (Squat depth/rep logic)
├── main.py                     # The main execution script
└── README.md                   # This file
```

### Architecture
- **`PersonalTrainerAI`**: The central brain. It handles receiving frames, drawing the visual overlay, and routing the data to the correct exercise module.
- **`BaseExercise`**: The parent class that provides reusable math logic (like angle and vector calculations).
- **Exercise Modules (`PushupExercise`, `SquatExercise`)**: Independent modules that define the specific angles, thresholds, and form-checking rules for an individual workout. 

## Under the Hood: Rep Counting & Form Checking Logic

This project leverages Facebook's **Detectron2** library (specifically `keypoint_rcnn_R_50_FPN_3x`) to extract the 17 standard COCO keypoints for the human body in real-time. By tracking the coordinates and confidence scores of specific joints, the AI can perform complex bio-mechanical analysis.

### 1. Handling Camera Angles and Occlusion
To make the tracker robust against different camera angles (like a pure side-profile where half the body is hidden), the system uses the raw confidence scores returned by the Detectron2 model.
- The AI dynamically calculates the total confidence of the Left side (Left Shoulder, Elbow, Wrist, Hip, Ankle) versus the Right side.
- It automatically selects the side facing the camera (the side with the highest confidence sum).
- If any critical joint on the selected side drops below a confidence threshold, the AI pauses the analysis (displaying "Adjusting (Joint Hidden)...") to prevent wild skeleton hallucinations.

### 2. Mathematics for Body Angles
Instead of relying on basic slopes (which can cause `DivisionByZero` errors on vertical lines), the AI uses **Vectors and Dot Products** to accurately calculate the internal angles between joints.
Given three points `P1`, `P2` (the vertex), and `P3`:
1. It creates two vectors originating from `P2`: `v1 = P1 - P2` and `v2 = P3 - P2`.
2. It calculates the dot product and the magnitudes of the vectors.
3. The angle is derived using the arccosine function.

### 3. State Machine & Rep Counting
The exercises track movement using a simple State Machine (`IDLE`, `DOWN`, `UP`).
- **Pushup Example**: The system tracks the elbow angle (`Shoulder -> Elbow -> Wrist`). When the angle dips below `90°`, the state changes to `DOWN`. When the user pushes back up and the angle exceeds `150°`, the state changes to `UP`, completing the rep.

### 4. Strict Form Checking
Rather than just checking form at the moment a rep is completed, the AI monitors posture throughout the *entire* duration of the movement.
- **Pushup Example**: The system calculates the body's straightness using the angle between the `Shoulder -> Hip -> Ankle`. 
- A standard pushup requires a straight back (angle > `145°`). 
- If the hips sag or the knees touch the floor at *any point* while the state is `DOWN`, a `rep_had_bad_form` flag is permanently tripped for that rep.
- The user is warned on-screen ("Keep your back straight!"), and when they return to the `UP` position, the invalid rep is aggressively thrown out and not counted towards their total.

## Requirements
- Python 3.x
- [Detectron2](https://github.com/facebookresearch/detectron2)
- PyTorch
- OpenCV (`cv2`)
- NumPy

## How to Run

You can run the fitness trainer on any video file. Simply pass the video path and the exercise mode you want to track as command-line arguments.

1. Navigate to the project directory:
   ```bash
   cd AIFitnessTrainer
   ```

2. Run the tracker on a video:
   ```bash
   # Run squat tracker
   python main.py /path/to/your/squat_video.mp4 squat

   # Run pushup tracker
   python main.py /path/to/your/pushup_video.mp4 pushup
   ```

3. Output:
   The script will process the video and save the resulting video with the AI UI overlay to `output_fitness.mp4` in the current directory.

## Adding a New Exercise
To add a new exercise (e.g., Pull-ups):
1. Create a new file in the `exercises/` folder (e.g., `pullup.py`).
2. Create a class `PullupExercise` that inherits from `BaseExercise`.
3. Override the `analyze_frame()` method to define the logic.
4. Register it in `main.py` using `assistant.register_exercise("pullup", PullupExercise())`.
