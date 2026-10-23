import cv2
import numpy as np
import argparse


def order_barcode_points(box):
    """
    Sắp xếp 4 điểm theo thứ tự OpenCV BarcodeDetector yêu cầu:

    bottom-left
    top-left
    top-right
    bottom-right
    """

    pts = np.array(box, dtype=np.float32).reshape(4, 2)

    # Tổng x + y
    s = pts.sum(axis=1)

    # Hiệu y - x
    diff = np.diff(pts, axis=1).reshape(-1)

    top_left = pts[np.argmin(s)]
    bottom_right = pts[np.argmax(s)]

    top_right = pts[np.argmin(diff)]
    bottom_left = pts[np.argmax(diff)]

    return np.array(
        [
            bottom_left,
            top_left,
            top_right,
            bottom_right
        ],
        dtype=np.float32
    )


def detect_barcode(image):

    # ==============================
    # 1. Chuyển sang grayscale
    # ==============================

    gray = cv2.cvtColor(
        image,
        cv2.COLOR_BGR2GRAY
    )

    # ==============================
    # 2. Tìm gradient
    # ==============================

    grad_x = cv2.Scharr(
        gray,
        cv2.CV_32F,
        1,
        0
    )

    grad_y = cv2.Scharr(
        gray,
        cv2.CV_32F,
        0,
        1
    )

    gradient = cv2.subtract(
        grad_x,
        grad_y
    )

    gradient = cv2.convertScaleAbs(
        gradient
    )

    # ==============================
    # 3. Blur
    # ==============================

    blurred = cv2.GaussianBlur(
        gradient,
        (5, 5),
        0
    )

    # ==============================
    # 4. Threshold
    # ==============================

    _, thresh = cv2.threshold(
        blurred,
        0,
        255,
        cv2.THRESH_BINARY + cv2.THRESH_OTSU
    )

    # ==============================
    # 5. Morphology
    # nối các vạch barcode
    # ==============================

    kernel = cv2.getStructuringElement(
        cv2.MORPH_RECT,
        (21, 7)
    )

    closed = cv2.morphologyEx(
        thresh,
        cv2.MORPH_CLOSE,
        kernel
    )

    closed = cv2.erode(
        closed,
        None,
        iterations=2
    )

    closed = cv2.dilate(
        closed,
        None,
        iterations=2
    )

    # ==============================
    # 6. Tìm contour
    # ==============================

    contours, _ = cv2.findContours(
        closed,
        cv2.RETR_EXTERNAL,
        cv2.CHAIN_APPROX_SIMPLE
    )

    if len(contours) == 0:
        return None, {
            "gray": gray,
            "gradient": gradient,
            "threshold": thresh,
            "morphology": closed
        }

    # ==============================
    # 7. Lấy contour lớn nhất
    # ==============================

    barcode_contour = max(
        contours,
        key=cv2.contourArea
    )

    area = cv2.contourArea(
        barcode_contour
    )

    if area < 100:
        return None, {
            "gray": gray,
            "gradient": gradient,
            "threshold": thresh,
            "morphology": closed
        }

    # ==============================
    # 8. Bounding box xoay
    # ==============================

    rect = cv2.minAreaRect(
        barcode_contour
    )

    center, size, angle = rect

    width, height = size

    # Nới bounding box ra một chút
    # để decoder không bị mất mép barcode
    width *= 1.15
    height *= 1.30

    expanded_rect = (
        center,
        (width, height),
        angle
    )

    box = cv2.boxPoints(
        expanded_rect
    )

    # ==============================
    # 9. Không cho tọa độ vượt khỏi ảnh
    # ==============================

    h, w = image.shape[:2]

    box[:, 0] = np.clip(
        box[:, 0],
        0,
        w - 1
    )

    box[:, 1] = np.clip(
        box[:, 1],
        0,
        h - 1
    )

    # Sắp xếp điểm để decoder dùng được
    box = order_barcode_points(box)

    debug_images = {
        "gray": gray,
        "gradient": gradient,
        "threshold": thresh,
        "morphology": closed
    }

    return box, debug_images


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "-i",
        "--image",
        required=True,
        help="Path to barcode image"
    )

    parser.add_argument(
        "--show",
        action="store_true",
        help="Show processing steps"
    )

    args = parser.parse_args()

    # Đọc ảnh
    image = cv2.imread(
        args.image
    )

    if image is None:
        print(
            f"ERROR: Cannot open image: {args.image}"
        )
        return

    # Detect
    box, debug = detect_barcode(
        image
    )

    if box is None:

        print("Barcode not detected.")

    else:

        print("Barcode detected.")

        draw_box = box.astype(
            np.int32
        )

        cv2.drawContours(
            image,
            [draw_box],
            -1,
            (0, 255, 0),
            3
        )

    cv2.imshow(
        "Barcode Detection",
        image
    )

    if args.show:

        cv2.imshow(
            "1 - Gray",
            debug["gray"]
        )

        cv2.imshow(
            "2 - Gradient",
            debug["gradient"]
        )

        cv2.imshow(
            "3 - Threshold",
            debug["threshold"]
        )

        cv2.imshow(
            "4 - Morphology",
            debug["morphology"]
        )

    cv2.waitKey(0)
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()