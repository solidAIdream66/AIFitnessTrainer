import os
import sys
import cv2
import detectron2
from detectron2.utils.logger import setup_logger
from detectron2 import model_zoo
from detectron2.engine import DefaultPredictor
from detectron2.config import get_cfg

from core.trainer_assistant import PersonalTrainerAI
from exercises.pushup import PushupExercise
from exercises.squat import SquatExercise

setup_logger()

def setup_detectron2():
    cfg = get_cfg()
    cfg.merge_from_file(model_zoo.get_config_file("COCO-Keypoints/keypoint_rcnn_R_50_FPN_3x.yaml"))
    cfg.MODEL.ROI_HEADS.SCORE_THRESH_TEST = 0.5
    cfg.MODEL.WEIGHTS = model_zoo.get_checkpoint_url("COCO-Keypoints/keypoint_rcnn_R_50_FPN_3x.yaml")
    return DefaultPredictor(cfg)

def find_primary_person_keypoints(outputs):
    scores = outputs["instances"].scores
    valid_indices = [i for i, s in enumerate(scores) if s > 0.9]
    if not valid_indices:
        return None
    # Assuming index 0 is the primary person
    return outputs["instances"].pred_keypoints[valid_indices[0]].to("cpu").numpy()

def main(video_path, exercise_mode=None):
    predictor = setup_detectron2()
    
    # Initialize the Assistant
    assistant = PersonalTrainerAI()
    assistant.register_exercise("pushup", PushupExercise())
    assistant.register_exercise("squat", SquatExercise())
    
    if exercise_mode:
        assistant.set_exercise(exercise_mode)
        
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        print(f"Error opening video {video_path}")
        return

    out_path = "output_fitness.mp4"
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fps = cap.get(cv2.CAP_PROP_FPS) or 10.0
    # Output to mp4
    out = cv2.VideoWriter(out_path, cv2.VideoWriter_fourcc(*'mp4v'), fps/2, (width, height))

    cnt = 0
    while True:
        ret, frame = cap.read()
        if not ret:
            break
            
        # Process every 2nd frame for speed
        if cnt % 2 == 0:
            outputs = predictor(frame)
            keypoints = find_primary_person_keypoints(outputs)
            
            if keypoints is not None:
                frame = assistant.process_video_stream(frame, keypoints)
                
            out.write(frame)
            
        cnt += 1
        
    cap.release()
    out.release()
    print(f"Done! Output saved to {out_path}")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python main.py <video_path> [pushup|squat]")
    else:
        video = sys.argv[1]
        mode = sys.argv[2] if len(sys.argv) > 2 else None
        main(video, mode)
