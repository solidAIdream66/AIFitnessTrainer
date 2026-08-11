from core.base_exercise import BaseExercise

class SquatExercise(BaseExercise):
    """
    Squat specific analysis logic.
    """
    def __init__(self):
        super().__init__()
        self.SQUAT_DEPTH_THRESH = 30  # degrees relative to horizontal
        self.MIN_KNEE_ANGLE = 0
        self.frames_since_last_rep = 0
        self.MIN_FRAMES_BETWEEN_REPS = 10

    def analyze_frame(self, keypoints):
        if len(keypoints) < 17:
            return []
            
        l_hip = keypoints[11][:2]
        l_knee = keypoints[13][:2]
        l_ankle = keypoints[15][:2]
        r_hip = keypoints[12][:2]
        r_knee = keypoints[14][:2]
        r_ankle = keypoints[16][:2]

        # Calculate angles relative to horizontal for depth check
        l_hip_knee_angle = self.get_angle_with_horizontal(l_hip, l_knee)
        r_hip_knee_angle = self.get_angle_with_horizontal(r_hip, r_knee)
        
        # Calculate angle between knees
        # A simple vector angle or slope logic. Using relative vectors for simplicity:
        angle_btw_knees = self.get_angle(l_ankle, l_knee, r_knee) # Just a placeholder representation
        
        # Form Check (Posture) - For squat we can check back angle if we use shoulders
        # Here we just check depth and knee positioning
        is_squatting = (l_hip_knee_angle < self.SQUAT_DEPTH_THRESH and r_hip_knee_angle < self.SQUAT_DEPTH_THRESH)
        
        self.check_form(is_squatting)
        self.count_reps(is_squatting)

        lines = [
            (l_hip, l_knee, (255, 255, 0)),
            (l_knee, l_ankle, (0, 255, 0)),
            (r_hip, r_knee, (255, 255, 0)),
            (r_knee, r_ankle, (0, 255, 0)),
            (l_knee, r_knee, (255, 255, 0)),
            (l_hip, r_hip, (255, 0, 0))
        ]
        return lines

    def check_form(self, is_squatting):
        # A full squat script would check knee-over-toes or back posture.
        if is_squatting:
            self.feedback_msg = "Good depth!"
        else:
            self.feedback_msg = "Keep going..."
        self.is_bad_form = False

    def count_reps(self, is_squatting):
        self.frames_since_last_rep += 1
        
        if is_squatting:
            self.state = "DOWN"
        elif self.state == "DOWN" and not is_squatting:
            if self.frames_since_last_rep > self.MIN_FRAMES_BETWEEN_REPS:
                self.state = "UP"
                self.reps += 1
                self.feedback_msg = f"Good squat! Total: {self.reps}"
                self.frames_since_last_rep = 0
