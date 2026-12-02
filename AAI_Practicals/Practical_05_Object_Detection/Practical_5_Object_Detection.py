"""
PRACTICAL 5
Aim : Implementing a computer vision project - Object Detection.

Model : SSD MobileNet V2 trained on COCO (90 classes, 80 used) - TensorFlow
        Object Detection API frozen graph, run with TensorFlow 2 (tf.compat.v1).

Improvements over the journal code:
  * NO hard-coded "C:\\Users\\..." paths - everything is relative to this file
  * model is downloaded + extracted automatically (no WinRAR step needed)
  * the TF session is created ONCE (journal re-created it for every image)
  * OpenCV reads BGR but the model expects RGB -> image is converted
  * label map parsed with a regex (robust to formatting), unknown ids handled
  * result image is SAVED to outputs/ (cv2.imshow is optional via --show)
  * prints a table of detections with confidence and box coordinates
  * also supports a webcam / video file (--video 0)

Install : pip install tensorflow opencv-python numpy
Run     : python Practical_5_Object_Detection.py
          python Practical_5_Object_Detection.py --image images/street_scene.jpg --threshold 0.4 --show
          python Practical_5_Object_Detection.py --model ssdlite_mobilenet_v2_coco_2018_05_09
          python Practical_5_Object_Detection.py --video 0          (webcam, press q to quit)

Resources in this folder:
  data/mscoco_label_map.pbtxt   - COCO class id -> name
  images/street_scene.jpg       - sample test image
  models/<model_name>/frozen_inference_graph.pb
        -> downloaded automatically on first run by download_model.py
"""
import os
import re
import time
import zlib
import argparse
import numpy as np
import cv2

os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "2")
import tensorflow as tf

from download_model import ensure_model, DEFAULT_MODEL

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
LABEL_MAP = os.path.join(BASE_DIR, "data", "mscoco_label_map.pbtxt")
DEFAULT_IMAGE = os.path.join(BASE_DIR, "images", "street_scene.jpg")
OUT_DIR = os.path.join(BASE_DIR, "outputs")


def load_label_map(path):
    """Parse 'item { id: N  display_name: "xyz" }' blocks into {id: name}."""
    text = open(path, encoding="utf-8").read()
    labels = {}
    for block in re.findall(r"item\s*\{(.*?)\}", text, flags=re.S):
        id_match = re.search(r"\bid:\s*(\d+)", block)
        name_match = (re.search(r'display_name:\s*"([^"]+)"', block)
                      or re.search(r'name:\s*"([^"]+)"', block))
        if id_match and name_match:
            labels[int(id_match.group(1))] = name_match.group(1)
    return labels


class ObjectDetector:
    def __init__(self, graph_path, labels):
        self.labels = labels
        self.graph = tf.Graph()
        with self.graph.as_default():
            graph_def = tf.compat.v1.GraphDef()
            with tf.io.gfile.GFile(graph_path, "rb") as f:
                graph_def.ParseFromString(f.read())
            tf.import_graph_def(graph_def, name="")
        self.sess = tf.compat.v1.Session(graph=self.graph)    # created once
        g = self.graph.get_tensor_by_name
        self.image_tensor = g("image_tensor:0")
        self.outputs = [g("detection_boxes:0"), g("detection_scores:0"),
                        g("detection_classes:0"), g("num_detections:0")]

    def detect(self, bgr_image, threshold=0.5):
        rgb = cv2.cvtColor(bgr_image, cv2.COLOR_BGR2RGB)       # model expects RGB
        boxes, scores, classes, num = self.sess.run(
            self.outputs, feed_dict={self.image_tensor: rgb[np.newaxis, ...]})
        h, w = bgr_image.shape[:2]
        results = []
        for i in range(int(num[0])):
            if scores[0][i] < threshold:
                continue
            ymin, xmin, ymax, xmax = boxes[0][i]
            cid = int(classes[0][i])
            results.append({
                "label": self.labels.get(cid, f"class {cid}"),
                "score": float(scores[0][i]),
                "box": (int(xmin * w), int(ymin * h), int(xmax * w), int(ymax * h)),
            })
        return results

    def close(self):
        self.sess.close()


def draw(image, detections):
    out = image.copy()
    for d in detections:
        # deterministic colour per class name
        colour = tuple(int(c) for c in np.random.default_rng(zlib.crc32(d["label"].encode()))
                       .integers(60, 255, 3))
        x1, y1, x2, y2 = d["box"]
        cv2.rectangle(out, (x1, y1), (x2, y2), colour, 2)
        caption = f'{d["label"]}: {d["score"]:.2f}'
        (tw, th), _ = cv2.getTextSize(caption, cv2.FONT_HERSHEY_SIMPLEX, 0.55, 1)
        y_text = max(y1, th + 6)
        cv2.rectangle(out, (x1, y_text - th - 6), (x1 + tw + 4, y_text), colour, -1)
        cv2.putText(out, caption, (x1 + 2, y_text - 4), cv2.FONT_HERSHEY_SIMPLEX,
                    0.55, (0, 0, 0), 1, cv2.LINE_AA)
    return out


def run_image(detector, path, threshold, show):
    image = cv2.imread(path)
    if image is None:
        raise FileNotFoundError(f"Could not read image: {path}")
    start = time.time()
    detections = detector.detect(image, threshold)
    elapsed = time.time() - start

    print(f"\nImage: {os.path.basename(path)}  ({image.shape[1]}x{image.shape[0]})  "
          f"inference {elapsed:.2f}s")
    print(f"{'#':>2}  {'Object':<15}{'Confidence':>10}   Box (x1, y1, x2, y2)")
    for n, d in enumerate(sorted(detections, key=lambda d: -d["score"]), 1):
        print(f"{n:>2}  {d['label']:<15}{d['score']:>10.2f}   {d['box']}")
    if not detections:
        print("No objects above threshold - try a lower --threshold")

    counts = {}
    for d in detections:
        counts[d["label"]] = counts.get(d["label"], 0) + 1
    print("Summary:", ", ".join(f"{v} x {k}" for k, v in counts.items()) or "none")

    result = draw(image, detections)
    os.makedirs(OUT_DIR, exist_ok=True)
    out_path = os.path.join(OUT_DIR, "detected_" + os.path.splitext(os.path.basename(path))[0] + ".jpg")
    cv2.imwrite(out_path, result)
    print(f"Annotated image saved to: {out_path}")

    if show:
        cv2.imshow("Object Detection", result)
        cv2.waitKey(0)
        cv2.destroyAllWindows()


def run_video(detector, source, threshold):
    cap = cv2.VideoCapture(int(source) if str(source).isdigit() else source)
    if not cap.isOpened():
        raise RuntimeError(f"Cannot open video source {source}")
    print("Press 'q' to quit.")
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        cv2.imshow("Object Detection (q to quit)", draw(frame, detector.detect(frame, threshold)))
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break
    cap.release()
    cv2.destroyAllWindows()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--image", default=DEFAULT_IMAGE)
    parser.add_argument("--model", default=DEFAULT_MODEL)
    parser.add_argument("--threshold", type=float, default=0.5)
    parser.add_argument("--show", action="store_true", help="open a window with the result")
    parser.add_argument("--video", default=None, help="webcam index (0) or video file")
    args = parser.parse_args()

    labels = load_label_map(LABEL_MAP)
    print(f"Loaded {len(labels)} COCO labels.")
    graph_path = ensure_model(args.model)
    detector = ObjectDetector(graph_path, labels)
    try:
        if args.video is not None:
            run_video(detector, args.video, args.threshold)
        else:
            run_image(detector, args.image, args.threshold, args.show)
    finally:
        detector.close()


if __name__ == "__main__":
    main()
