from core.base_exercise import BaseExercise

class PushupExercise(BaseExercise):
    """
    Pushup specific analysis logic.
    """
    def __init__(self):
        super().__init__()
        self.ELBOW_DOWN_THRESH = 90
        self.ELBOW_UP_THRESH = 150
        self.BODY_STRAIGHT_THRESH = 155
        self.rep_had_bad_form = False

    def analyze_frame(self, keypoints):
        if len(keypoints) < 17:
            return []
            
        # Left side indices: 5 (Shoulder), 7 (Elbow), 9 (Wrist), 11 (Hip), 15 (Ankle)
        left_kps = [keypoints[i] for i in [5, 7, 9, 11, 15]]
        left_conf = sum(kp[2] for kp in left_kps)
        
        # Right side indices: 6 (Shoulder), 8 (Elbow), 10 (Wrist), 12 (Hip), 16 (Ankle)
        right_kps = [keypoints[i] for i in [6, 8, 10, 12, 16]]
        right_conf = sum(kp[2] for kp in right_kps)

        # Pick the side facing the camera (highest total confidence)
        active_kps = left_kps if left_conf > right_conf else right_kps

        # Proceed with coordinates
        shoulder = active_kps[0][:2]
        elbow = active_kps[1][:2]
        wrist = active_kps[2][:2]
        hip = active_kps[3][:2]
        ankle = active_kps[4][:2]

        elbow_angle = self.get_angle(shoulder, elbow, wrist)
        body_angle = self.get_angle(shoulder, hip, ankle)

        self.check_form(body_angle)
        self.count_reps(elbow_angle)

        # Return lines to draw: (pt1, pt2, color)
        lines = [
            (shoulder, elbow, (0, 255, 0)),
            (elbow, wrist, (0, 255, 0)),
            (shoulder, hip, (255, 0, 0)),
            (hip, ankle, (255, 0, 0))
        ]
        return lines

    def check_form(self, body_angle):
        if body_angle < self.BODY_STRAIGHT_THRESH:
            self.is_bad_form = True
            self.feedback_msg = "Keep your back straight!"
            # If they break form, flag the current rep as invalid
            self.rep_had_bad_form = True
        else:
            self.is_bad_form = False
            if not self.rep_had_bad_form:
                self.feedback_msg = "Good form!"

    def count_reps(self, elbow_angle):
        if elbow_angle < self.ELBOW_DOWN_THRESH:
            self.state = "DOWN"
            
        elif self.state == "DOWN" and elbow_angle > self.ELBOW_UP_THRESH:
            self.state = "UP"
            if not self.rep_had_bad_form:
                self.reps += 1
                self.feedback_msg = f"Great rep! Total: {self.reps}"
            else:
                self.feedback_msg = f"Invalid rep (bad form). Total: {self.reps}"
                
            # Reset for the next rep
            self.rep_had_bad_form = False
