#!/usr/bin/env python3.14
"""Open the first working camera and show the OpenCV feed. Press q to quit."""

import sys

import cv2

MAX_INDEX = 4


def open_camera():
    for index in range(MAX_INDEX):
        cap = cv2.VideoCapture(index, cv2.CAP_AVFOUNDATION)
        if not cap.isOpened():
            cap.release()
            continue
        ok, frame = cap.read()
        if ok and frame is not None:
            print(f"camera index {index}: {frame.shape[1]}x{frame.shape[0]}")
            return cap
        cap.release()
        print(f"index {index}: opened, no frame")
    return None


def main():
    cap = open_camera()
    if cap is None:
        print("no camera frame (USB has no UVC device; check Camera permission)", file=sys.stderr)
        return 1

    window = "cam"
    cv2.namedWindow(window, cv2.WINDOW_NORMAL)
    while True:
        ok, frame = cap.read()
        if not ok:
            print("read failed", file=sys.stderr)
            break
        cv2.imshow(window, frame)
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    cap.release()
    cv2.destroyAllWindows()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
