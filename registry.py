class TrackRegistry:
    def __init__(self, max_history_frames=30):
        self.max_history = max_history_frames
        self.records = {}

    def record_position(self, track_id, x, y, obj_class):
        if track_id not in self.records:
            self.records[track_id] = {'class': obj_class, 'path': []}

        self.records[track_id]['path'].append((x, y))

        if len(self.records[track_id]['path']) > self.max_history:
            self.records[track_id]['path'].pop(0)

    def remove_stale_tracks(self, active_track_ids):
        stale_ids = set(self.records.keys()) - set(active_track_ids)
        for stale_id in stale_ids:
            del self.records[stale_id]

    def get_valid_tracklets(self, required_length):
        valid_tracks = {}
        for track_id, data in self.records.items():
            if len(data['path']) >= required_length:
                valid_tracks[track_id] = {
                    'class': data['class'],
                    'path': data['path'][-required_length:]
                }
        return valid_tracks