# === PC: minimal stream client (send request + receive/show frames) ===

# import json
# import socket
import threading
# from multiprocessing import Manager
# from time import sleep, time_ns

# import requests
# from flask import Flask, jsonify, request

from stream_listener import StreamListener
from config import get_config

# app = Flask(__name__)
task_manager = {}

# Shared state for obstacle data (NOT USED for streaming)
# shared_state = {
#     'obstacle_data': None,
#     'path': None
# }

class Task1PC:
    def __init__(self, config):
        self.config = config
        # self.manager = Manager()
        # self.process_PC_receive = None
        # self.process_PC_stream = None
        self.exit = False
        self.stream_thread = None

        # TCP control channel (NOT USED for streaming-only)
        # self.host = "192.168.37.37"
        # self.port = 5000
        # self.client_socket = None
        # self.stream_closed = False

        # Stream listener (this triggers the UDP "stream_request" to the Pi)
        # print(f"! -- initialising weights file: {config.task1_weights}....")
        # self.stream_listener = StreamListener(config.task1_weights)
        self.stream_listener = StreamListener(None)  # no weights

        # Detection/stitching state (NOT USED now)
        # self.IMG_BLACKLIST = ["marker"]
        # self.prev_image = None
        # self.img_time_dict = {}
        # self.time_advance_ns = 0.75e9
        # self.time_threshold_ns = 1.5e9
        # self.img_pending_arr = []
        # self.stitching_img_dict = {}
        # self.stitching_arr = []
        # self.should_stitch = False
        # self.stitch_len = 8
        # self.filename = "task1"
        # self.start_time = time_ns()

    def start(self):
        # Only start the stream listener thread
        self.stream_thread = threading.Thread(target=self.stream_start, daemon=True)
        self.stream_thread.start()

    # def connect(self): ...
    # def pc_receive(self): ...

    def stream_start(self):
        """
        Start reading the UDP video stream from the RPi.
        This call sends the 'stream_request' internally and then receives frames.
        """
        self.stream_listener.start_stream_read(
            self.on_result,
            self.on_disconnect,
            # conf_threshold=self.config.conf_threshold,
            show_video=True  # show frames in an OpenCV window
        )

    # def on_result(self, result, frame):
    def on_result(self, frame):

        """
        Per-frame callback from StreamListener.
        For streaming-only, no work needed; StreamListener handles display.
        """
        return

    def on_disconnect(self):
        print("Stream disconnected.")
        self.exit = True

    # def disconnect(self): ...
    # def interval_overlap(self, int1, int2): ...
    # def check_timestamp(self, img_id, timestamp, old_time, cur_time): ...
    # def match_image(self, obstacle_id, img_id): ...

# @app.route("/stop_task", methods=["POST"])
# def stop_task(): ...

# @app.route("/command", methods=["POST"])
# def handle_command(): ...

# @app.route('/')
# def home():
#     return "Welcome to the Flask app!"

def main():
    """
    Minimal entrypoint: create Task1PC and start only the stream listener.
    No Flask server, no TCP control, no stitching.
    """
    config = get_config()

    print("# ------------- Running Task 1 PC (STREAM ONLY) ---------------- #")
    task_manager["task1_pc"] = Task1PC(config)
    task_manager["task1_pc"].start()

    # Keep main thread alive while stream thread runs
    try:
        while True:
            import time
            time.sleep(0.5)
            if task_manager["task1_pc"].exit:
                break
    except KeyboardInterrupt:
        print("KeyboardInterrupt: exiting.")

if __name__ == "__main__":
    main()
