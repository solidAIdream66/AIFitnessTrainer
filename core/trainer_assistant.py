import cv2

class PersonalTrainerAI:
    """
    Main manager for the AI Fitness Trainer. 
    Handles switching between exercises and drawing real-time UI.
    """
    def __init__(self):
        self.current_exercise_name = None
        self.active_checker = None
        self.exercise_catalog = {}

    def register_exercise(self, name, checker_instance):
        """Registers a new exercise module."""
        self.exercise_catalog[name] = checker_instance

    def judge_exercise_type(self, keypoints):
        """
        AI logic to auto-detect what exercise the user is doing.
        For now, defaults to pushup or squat if we want a manual override.
        """
        # Placeholder: Defaulting to pushup if unregistered, or just picking the first one
        if len(self.exercise_catalog) > 0:
            first_exercise = list(self.exercise_catalog.keys())[0]
            self.set_exercise(first_exercise)

    def set_exercise(self, exercise_name):
        if exercise_name in self.exercise_catalog:
            self.current_exercise_name = exercise_name
            self.active_checker = self.exercise_catalog[exercise_name]
            print(f"PersonalTrainerAI: Switched mode to {exercise_name.upper()}")

    def process_video_stream(self, frame, keypoints_data):
        """
        Called every time the camera captures a new frame.
        keypoints_data should be the raw keypoints array for the primary person.
        """
        # 1. Auto-detect exercise if not set
        if not self.active_checker:
            self.judge_exercise_type(keypoints_data)
            if not self.active_checker:
                cv2.putText(frame, "Detecting Exercise...", (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 1, (255,255,0), 2)
                return frame

        # 2. Pass data to the specific exercise checker
        lines_to_draw = self.active_checker.analyze_frame(keypoints_data)
        
        # 3. Draw skeleton overlay
        if lines_to_draw:
            for pt1, pt2, color in lines_to_draw:
                cv2.line(frame, (int(pt1[0]), int(pt1[1])), (int(pt2[0]), int(pt2[1])), color, 3, 8)

        # 4. Get real-time feedback to draw on the screen
        stats = self.active_checker.get_stats()
        
        # 5. Draw UI
        color = (0, 0, 255) if stats["bad_form"] else (0, 255, 0)
        cv2.putText(frame, f"Mode: {self.current_exercise_name.upper()}", (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 1, (255,255,255), 2)
        cv2.putText(frame, f"Reps: {stats['reps']} ({stats['state']})", (20, 80), cv2.FONT_HERSHEY_SIMPLEX, 1, (255,255,255), 2)
        cv2.putText(frame, f"Feedback: {stats['feedback']}", (20, 120), cv2.FONT_HERSHEY_SIMPLEX, 1, color, 2)

        return frame
