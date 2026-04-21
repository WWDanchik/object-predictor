import cv2

from ultralytics import YOLO


class ObjectTracker:
    def __init__(self, model_path="yolo11l.pt", conf_threshold=0.05):
        self.model = YOLO(model_path)
        self.conf_threshold = conf_threshold
        self.target_classes = [2, 3, 5, 7]

    def process_video(self, video_path, registry, predictor, delay=30):
        cap = cv2.VideoCapture(video_path)
        if not cap.isOpened():
            return

        while cap.isOpened():
            success, frame = cap.read()
            if not success:
                break

            results = self.model.track(
                frame,
                persist=True,
                tracker="bytetrack.yaml",
                verbose=False,
                conf=self.conf_threshold,
                imgsz=1280
            )

            active_ids = []
            boxes_data = results[0].boxes

            if boxes_data is not None:
                for i in range(len(boxes_data)):
                    cls = int(boxes_data.cls[i])

                    if cls in self.target_classes:
                        box = boxes_data.xyxy[i].cpu().numpy()
                        x1, y1, x2, y2 = map(int, box)

                        cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)

                        if boxes_data.id is not None:
                            track_id = int(boxes_data.id[i])
                            cx, cy = (x1 + x2) // 2, (y1 + y2) // 2

                            registry.record_position(track_id, cx, cy, cls)
                            active_ids.append(track_id)

                            cv2.putText(frame, f"ID:{track_id}", (x1, y1 - 10), 0, 0.5, (0, 255, 0), 2)

            registry.remove_stale_tracks(active_ids)
            ready_data = registry.get_valid_tracklets(2)
            predictions = predictor.predict_linear(ready_data)

            for track_id, data in predictions.items():
                future = data['future']
                if future and track_id in registry.records:
                    curr = registry.records[track_id]['path'][-1]
                    cv2.line(frame, curr, future[-1], (0, 255, 255), 2)
                    cv2.circle(frame, future[-1], 4, (0, 0, 255), -1)

            cv2.imshow("High Precision Tracking", frame)
            if cv2.waitKey(delay) & 0xFF == ord('q'):
                break

        cap.release()
        cv2.destroyAllWindows()