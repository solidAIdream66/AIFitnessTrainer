import math

class BaseExercise:
    """
    Base class for any AI-analyzed exercise.
    """
    def __init__(self):
        self.reps = 0
        self.state = "IDLE"  # e.g., 'UP', 'DOWN'
        self.feedback_msg = "Ready to start!"
        self.is_bad_form = False

    def get_angle(self, p1, p2, p3):
        """Helper to calculate angle between 3 points (p2 is vertex)."""
        v1 = [p1[0] - p2[0], p1[1] - p2[1]]
        v2 = [p3[0] - p2[0], p3[1] - p2[1]]
        dot_prod = (v1[0] * v2[0]) + (v1[1] * v2[1])
        mag1 = math.sqrt(v1[0]**2 + v1[1]**2)
        mag2 = math.sqrt(v2[0]**2 + v2[1]**2)
        if mag1 * mag2 == 0: return 0
        cos_angle = max(min(dot_prod / (mag1 * mag2), 1.0), -1.0)
        return math.degrees(math.acos(cos_angle))

    def get_angle_with_horizontal(self, p1, p2):
        """Helper to calculate angle of line p1-p2 with the horizontal axis."""
        dx = p2[0] - p1[0]
        dy = p2[1] - p1[1]
        return math.degrees(math.atan2(abs(dy), abs(dx)))

    def analyze_frame(self, keypoints):
        """Main pipeline called per frame. Must be overridden by child classes."""
        raise NotImplementedError("Child classes must implement analyze_frame()")

    def get_stats(self):
        """Returns the current real-time stats for the UI to display."""
        return {
            "reps": self.reps,
            "state": self.state,
            "feedback": self.feedback_msg,
            "bad_form": self.is_bad_form
        }
