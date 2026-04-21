from tracker import ObjectTracker
from registry import TrackRegistry
from predictor import KinematicPredictor

registry = TrackRegistry(20)
predictor = KinematicPredictor(15)
tracker = ObjectTracker()

tracker.process_video("test_video2.mp4", registry, predictor, delay=30)