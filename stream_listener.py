import base64
import socket

import cv2
import numpy as np
# from ultralytics import YOLO  # <-- YOLO not used

# Used to connect to RPi streaming.
class StreamListener:
    # define constants.
    def define_constants(self):
        self.BUFF_SIZE = 65536
        self.HOST_ADDR = ("192.168.21.1", 5505)
        self.REQ_STREAM = b"stream_request"

    # pass in the weights file for use with YOLO.
    def __init__(self, weights):
        # define constants.
        self.define_constants()

        # initialise model.
        # self.model = YOLO(weights)  # <-- comment out YOLO

        # initialise socket.
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_RCVBUF, self.BUFF_SIZE)

        # timeout of 5 seconds to signal disconnect.
        self.sock.settimeout(5)

    # send stream request to socket.
    def req_stream(self):
        print("Sending request to HOST.")
        self.sock.sendto(self.REQ_STREAM, self.HOST_ADDR)

    # start streaming.
    # on_result(frame) will be called with the decoded frame.
    # on_disconnect() is called when the stream is ended.
    # pass show_video=False to avoid a live window.
    def start_stream_read(
            self, on_result, on_disconnect, conf_threshold=0.7, show_video=True
    ):
        # request for stream to be sent to this client.
        self.req_stream()

        while True:
            try:
                packet, _ = self.sock.recvfrom(self.BUFF_SIZE)
            except Exception:
                print("Timeout, ending stream")
                break

            # decode received packet (expecting base64-encoded JPEG)
            npdata = np.frombuffer(packet, dtype=np.uint8)
            frame = cv2.imdecode(npdata, cv2.IMREAD_COLOR)
            if frame is None:
                continue

            # --- YOLO logic removed ---
            # res = self.model.predict(
            #     frame,
            #     save=False,
            #     imgsz=frame.shape[1],
            #     conf=conf_threshold,
            #     verbose=False,
            # )[0]
            #
            # valid_ids = [30]
            # valid_boxes = []
            # for box in res.boxes:
            #     detected_img_id = int(box.cls[0].item())
            #     if detected_img_id not in valid_ids:
            #         valid_boxes.append(box)
            #
            # annotated_frame = frame
            # if len(valid_boxes) > 0:
            #     res.boxes = valid_boxes
            #     annotated_frame = res.plot()
            #     on_result(res, annotated_frame)
            # else:
            #     on_result(None, None)

            # Call with just the raw frame
            if on_result:
                on_result(frame)

            if show_video:
                cv2.imshow("Stream", frame)
                key = cv2.waitKey(1) & 0xFF
                if key == ord("q"):
                    break

        # call final disconnect handler.
        if on_disconnect:
            on_disconnect()

    # release all resources and close.
    def close(self):
        self.sock.close()
