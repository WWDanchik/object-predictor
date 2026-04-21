class KinematicPredictor:
    def __init__(self, prediction_horizon=30):
        self.horizon = prediction_horizon

    def predict_linear(self, valid_tracklets):
        predictions = {}

        for track_id, data in valid_tracklets.items():
            path = data['path']

            x_curr, y_curr = path[-1]
            x_prev, y_prev = path[-2]

            vx = x_curr - x_prev
            vy = y_curr - y_prev

            future_path = []
            for step in range(1, self.horizon + 1):
                pred_x = int(x_curr + (vx * step))
                pred_y = int(y_curr + (vy * step))
                future_path.append((pred_x, pred_y))

            predictions[track_id] = {
                'class': data['class'],
                'future': future_path
            }

        return predictions