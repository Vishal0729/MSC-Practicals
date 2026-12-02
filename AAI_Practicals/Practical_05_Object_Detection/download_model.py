"""
Helper for Practical 5 - downloads and extracts a pre-trained TensorFlow
Object Detection model (frozen graph) into ./models/<model_name>/

Run directly :  python download_model.py
                python download_model.py ssdlite_mobilenet_v2_coco_2018_05_09
It is also called automatically by Practical_5_Object_Detection.py.

Other models that work with the same code (TF1 detection model zoo):
  ssd_mobilenet_v2_coco_2018_03_29           (default, fast, ~67 MB graph)
  ssdlite_mobilenet_v2_coco_2018_05_09       (smaller / faster)
  faster_rcnn_inception_v2_coco_2018_01_28   (slower, more accurate)
"""
import os
import sys
import tarfile
import urllib.request

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODELS_DIR = os.path.join(BASE_DIR, "models")
DEFAULT_MODEL = "ssd_mobilenet_v2_coco_2018_03_29"
URL_TEMPLATE = "http://download.tensorflow.org/models/object_detection/{}.tar.gz"


def ensure_model(model_name=DEFAULT_MODEL):
    graph_path = os.path.join(MODELS_DIR, model_name, "frozen_inference_graph.pb")
    if os.path.exists(graph_path):
        return graph_path

    os.makedirs(MODELS_DIR, exist_ok=True)
    url = URL_TEMPLATE.format(model_name)
    tar_path = os.path.join(MODELS_DIR, model_name + ".tar.gz")
    print(f"Downloading {url}\n  -> {tar_path}")

    def progress(blocks, block_size, total):
        if total > 0:
            pct = min(100, blocks * block_size * 100 // total)
            print(f"\r  {pct:3d}%", end="", flush=True)

    try:
        urllib.request.urlretrieve(url, tar_path, reporthook=progress)
    except Exception as err:
        raise RuntimeError(
            f"\nDownload failed ({err}).\nDownload manually from:\n  {url}\n"
            f"and extract it so that this file exists:\n  {graph_path}") from err
    print("\nExtracting frozen_inference_graph.pb ...")
    with tarfile.open(tar_path, "r:gz") as tar:
        member = next(m for m in tar.getmembers() if m.name.endswith("frozen_inference_graph.pb"))
        member.name = os.path.join(model_name, "frozen_inference_graph.pb")
        tar.extract(member, MODELS_DIR)
    os.remove(tar_path)
    print(f"Model ready: {graph_path}")
    return graph_path


if __name__ == "__main__":
    ensure_model(sys.argv[1] if len(sys.argv) > 1 else DEFAULT_MODEL)
