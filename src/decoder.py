import cv2
import numpy as np
def extract_barcode(image, box):
    """
    Cắt và làm thẳng vùng barcode dựa trên bounding box.

    box có thứ tự:
        0: bottom-left
        1: top-left
        2: top-right
        3: bottom-right
    """

    bottom_left = box[0]
    top_left = box[1]
    top_right = box[2]
    bottom_right = box[3]

    # Thứ tự điểm dùng cho perspective transform
    src = np.array(
        [
            top_left,
            top_right,
            bottom_right,
            bottom_left
        ],
        dtype=np.float32
    )

    # Tính chiều rộng barcode
    width_top = np.linalg.norm(
        top_right - top_left
    )

    width_bottom = np.linalg.norm(
        bottom_right - bottom_left
    )

    width = int(
        max(width_top, width_bottom)
    )

    # Tính chiều cao barcode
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

    # Vị trí đích sau khi làm thẳng
    dst = np.array(
        [
            [0, 0],
            [width - 1, 0],
            [width - 1, height - 1],
            [0, height - 1]
        ],
        dtype=np.float32
    )

    # Ma trận biến đổi phối cảnh
    matrix = cv2.getPerspectiveTransform(
        src,
        dst
    )

    # Làm thẳng barcode
    warped = cv2.warpPerspective(
        image,
        matrix,
        (width, height)
    )

    return warped


def decode_barcode(image, box):
    """
    Decode barcode dựa trên bounding box
    đã được detector tìm ra.

    Return:
        data
        barcode_type
        barcode_crop
    """

    detector = cv2.barcode.BarcodeDetector()

    # =====================================================
    # CÁCH 1:
    # Decode trực tiếp từ bounding box của detector
    # =====================================================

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

    # =====================================================
    # CÁCH 2 - FALLBACK:
    #
    # Nếu decode trực tiếp thất bại:
    # crop → làm thẳng → thêm viền → phóng lớn → decode lại
    # =====================================================

    barcode_crop = extract_barcode(
        image,
        box
    )

    if barcode_crop is None:
        return None, None, None

    # Thêm vùng trắng xung quanh barcode
    barcode_crop = cv2.copyMakeBorder(
        barcode_crop,
        30,
        30,
        50,
        50,
        cv2.BORDER_CONSTANT,
        value=(255, 255, 255)
    )

    # Phóng lớn để decoder dễ đọc hơn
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

    # Detect được nhưng decode thất bại
    return None, None, barcode_crop