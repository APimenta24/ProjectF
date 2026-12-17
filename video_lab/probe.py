"""Local proof of concept; use only video files or direct media URLs you may process."""
import argparse
import json
from pathlib import Path
import cv2

def main():
    p = argparse.ArgumentParser()
    p.add_argument("video", help="Authorized local video file")
    p.add_argument("--seconds", type=float, default=300)
    p.add_argument("--interval", type=float, default=2)
    args = p.parse_args()
    if not Path(args.video).is_file():
        p.error("Provide a local video file; webpage URLs are not media files.")
    if not 0 < args.seconds <= 300 or args.interval < 1:
        p.error("Maximum 300 seconds, interval at least one second.")
    cap = cv2.VideoCapture(args.video)
    if not cap.isOpened():
        raise SystemExit("Cannot decode video")
    fps = cap.get(cv2.CAP_PROP_FPS)
    if not fps or fps <= 0:
        cap.release()
        raise SystemExit("Unknown frame rate")
    report = {"fps": fps, "width": int(cap.get(3)), "height": int(cap.get(4)), "samples": []}
    try:
        for i in range(int(args.seconds / args.interval)):
            t = i * args.interval
            cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000)
            ok, frame = cap.read()
            if not ok:
                break
            report["samples"].append({"requested_seconds": t, "decoded_seconds": cap.get(cv2.CAP_PROP_POS_MSEC)/1000, "shape": list(frame.shape)})
    finally:
        cap.release()
    print(json.dumps(report, indent=2))
if __name__ == "__main__":
    main()
