"""
test_ai.py - Test the trained best.onnx model on image files or a live webcam.

Usage (from JunkVend/ or JunkVend/rpi/):
    python rpi/test_ai.py --image path/to/bottle.jpg
    python rpi/test_ai.py --image path/to/folder_of_images/
    python rpi/test_ai.py --webcam
"""
import argparse
import os
import sys
import time

if sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8":
    sys.stdout.reconfigure(encoding="utf-8")

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import cv2
from ai.classifier import YOLOClassifier
from config import CAMERA_INDEX, CONFIDENCE_THRESHOLD

IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}


def print_result(label: str, result: dict):
    conf_pct = result["confidence"] * 100
    accepted = result["confidence"] >= CONFIDENCE_THRESHOLD
    status = "ACCEPTED" if accepted else f"LOW CONF (<{CONFIDENCE_THRESHOLD*100:.0f}%)"
    print(
        f"  {label:<30} -> raw={result['raw_class']:<10} "
        f"mapped={result['class_name']:<10} conf={conf_pct:5.1f}% [{status}]"
    )


def test_images(clf: YOLOClassifier, target: str):
    if os.path.isdir(target):
        files = [
            os.path.join(target, f)
            for f in sorted(os.listdir(target))
            if os.path.splitext(f)[1].lower() in IMAGE_EXTS
        ]
    elif os.path.isfile(target):
        files = [target]
    else:
        print(f"Path not found: {target}")
        sys.exit(1)

    if not files:
        print(f"No images found in: {target}")
        sys.exit(1)

    print(f"\nTesting {len(files)} image(s) with best.onnx:\n")
    for path in files:
        frame = cv2.imread(path)
        if frame is None:
            print(f"  [SKIP] Could not read image: {path}")
            continue
        res = clf.predict(frame)
        print_result(os.path.basename(path), res)


def test_webcam(clf: YOLOClassifier, cam_index: int):
    cap = cv2.VideoCapture(cam_index)
    if not cap.isOpened():
        print(f"Could not open webcam at index {cam_index}.")
        sys.exit(1)

    gui_available = True
    print(f"\nWebcam started (camera {cam_index}). Press Ctrl+C (or 'q' in window) to stop.\n")

    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                print("Failed to grab frame.")
                break

            res = clf.predict(frame)
            conf_pct = res["confidence"] * 100
            status = "ACCEPT" if res["confidence"] >= CONFIDENCE_THRESHOLD else "REJECT"
            text = f"{res['raw_class']} -> {res['class_name']} ({conf_pct:.1f}%) [{status}]"

            if gui_available:
                try:
                    color = (0, 200, 0) if status == "ACCEPT" else (0, 0, 255)
                    cv2.putText(frame, text, (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.8, color, 2)
                    cv2.imshow("JunkVend AI Test", frame)
                    if cv2.waitKey(1) & 0xFF == ord("q"):
                        break
                except cv2.error:
                    gui_available = False
                    print("[INFO] OpenCV GUI not available (headless); printing to console only.")

            time.sleep(0.3)
    except KeyboardInterrupt:
        print("\nStopped by user.")
    finally:
        cap.release()
        if gui_available:
            try:
                cv2.destroyAllWindows()
            except cv2.error:
                pass


def main():
    parser = argparse.ArgumentParser(description="Test JunkVend best.onnx bottle classifier")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--image", help="Path to a bottle image or folder of images")
    group.add_argument("--webcam", action="store_true", help="Run live classification from webcam")
    parser.add_argument("--camera", type=int, default=CAMERA_INDEX, help="Webcam index (default from config.py)")
    args = parser.parse_args()

    clf = YOLOClassifier()
    if args.image:
        test_images(clf, args.image)
    else:
        test_webcam(clf, args.camera)


if __name__ == "__main__":
    main()
