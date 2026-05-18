import os

import sys

import urllib.request



sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))



from utils.config import ASSETS_DIR, YOLO_CFG_PATH, YOLO_WEIGHTS_PATH, YOLO_LABELS_PATH





URLS = {

    YOLO_CFG_PATH: "https://raw.githubusercontent.com/AlexeyAB/darknet/master/cfg/yolov4-tiny.cfg",

    YOLO_WEIGHTS_PATH: "https://github.com/AlexeyAB/darknet/releases/download/yolov4/yolov4-tiny.weights",

    YOLO_LABELS_PATH: "https://raw.githubusercontent.com/pjreddie/darknet/master/data/coco.names",

}





def download(url, path):

    os.makedirs(os.path.dirname(path), exist_ok=True)

    if os.path.isfile(path) and os.path.getsize(path) > 0:

        print(f"exists: {path}")

        return

    print(f"downloading: {url}")

    urllib.request.urlretrieve(url, path)

    print(f"saved: {path}")





def main():

    for path, url in URLS.items():

        download(url, path)

    print("YOLO assets ready")





if __name__ == "__main__":

    main()

