import cv2
import numpy as np
import argparse

from detect_barcode_opencv import detect_barcode


def extract_barcode(image, box):
    """
    Cắt và làm thẳng barcode dựa trên
    bounding box lấy từ detector.
    """

    # box đang theo thứ tự:
    #
    # 0 bottom-left
    # 1 top-left
    # 2 top-right
    # 3 bottom-right

    bottom_left = box[0]
    top_left = box[1]
    top_right = box[2]
    bottom_right = box[3]

    # Chuyển sang thứ tự dùng cho perspective transform
    src = np.array(
        [
            top_left,
            top_right,
            bottom_right,
            bottom_left
        ],
        dtype=np.float32
    )

    # Tính chiều rộng
    width_top = np.linalg.norm(
        top_right - top_left
    )

    width_bottom = np.linalg.norm(
        bottom_right - bottom_left
    )

    width = int(
        max(width_top, width_bottom)
    )

    # Tính chiều cao
    height_left = np.linalg.norm(
        bottom_left - top_left
    )

    height_right = np.linalg.norm(
        bottom_right - top_right
    )

    height = int(
        max(height_left, height_right)
    )

    if width <= 0 or height <= 0:
        return None

    dst = np.array(
        [
            [0, 0],
            [width - 1, 0],
            [width - 1, height - 1],
            [0, height - 1]
        ],
        dtype=np.float32
    )

    matrix = cv2.getPerspectiveTransform(
        src,
        dst
    )

    warped = cv2.warpPerspective(
        image,
        matrix,
        (width, height)
    )

    return warped


def decode_barcode(image, box):

    detector = cv2.barcode.BarcodeDetector()

    # ============================================
    # CÁCH 1
    #
    # Decode trực tiếp bounding box do
    # detect_barcode_opencv.py tìm ra
    # ============================================

    points = np.array(
        [box],
        dtype=np.float32
    )

    success, decoded_info, decoded_type = \
        detector.decodeWithType(
            image,
            points
        )

    if success:

        for data, barcode_type in zip(
            decoded_info,
            decoded_type
        ):

            if data:
                return data, barcode_type, None

    # ============================================
    # CÁCH 2 - fallback
    #
    # Nếu decode trực tiếp thất bại:
    #
    # cắt riêng barcode
    # → làm thẳng
    # → phóng lớn
    # → decode lại
    # ============================================

    barcode_crop = extract_barcode(
        image,
        box
    )

    if barcode_crop is None:
        return None, None, None

    # Thêm vùng trắng xung quanh
    barcode_crop = cv2.copyMakeBorder(
        barcode_crop,
        30,
        30,
        50,
        50,
        cv2.BORDER_CONSTANT,
        value=(255, 255, 255)
    )

    # Phóng lớn để decoder đọc dễ hơn
    barcode_crop = cv2.resize(
        barcode_crop,
        None,
        fx=4,
        fy=4,
        interpolation=cv2.INTER_CUBIC
    )

    success, decoded_info, decoded_type, _ = \
        detector.detectAndDecodeWithType(
            barcode_crop
        )

    if success:

        for data, barcode_type in zip(
            decoded_info,
            decoded_type
        ):

            if data:
                return data, barcode_type, barcode_crop

    return None, None, barcode_crop


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "-i",
        "--image",
        required=True,
        help="Path to barcode image"
    )

    args = parser.parse_args()

    # ==============================
    # 1. Đọc ảnh
    # ==============================

    image = cv2.imread(
        args.image
    )

    if image is None:

        print(
            f"ERROR: Cannot open image: {args.image}"
        )

        return

    # ==============================
    # 2. GỌI FILE DETECTOR
    # ==============================

    box, _ = detect_barcode(
        image
    )

    if box is None:

        print("Detection: FAILED")
        print("Barcode was not found.")

        return

    print("Detection: OK")

    # ==============================
    # 3. DECODE
    # ==============================

    data, barcode_type, crop = \
        decode_barcode(
            image,
            box
        )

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

    # ==============================
    # 4. Kết quả
    # ==============================

    if data is not None:

        print("Decode: OK")
        print("---------------------")
        print(f"Type : {barcode_type}")
        print(f"Data : {data}")
        print("---------------------")

        top_left = box[1]

        text_position = (
            int(top_left[0]),
            max(
                20,
                int(top_left[1]) - 10
            )
        )

        cv2.putText(
            image,
            f"{barcode_type}: {data}",
            text_position,
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            (0, 255, 0),
            2
        )

    else:

        print("Decode: FAILED")
        print(
            "Barcode region was detected, "
            "but its data could not be decoded."
        )

    # ==============================
    # 5. Hiển thị
    # ==============================

    cv2.imshow(
        "Barcode Result",
        image
    )

    if crop is not None:

        cv2.imshow(
            "Barcode Crop Sent To Decoder",
            crop
        )

    cv2.waitKey(0)
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()