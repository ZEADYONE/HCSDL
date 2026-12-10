"""Display layout of each descriptor, using the extractor's dimensions and order."""

import numpy as np

from app.features.color import JOINT_BINS, SPATIAL_BINS
from app.features.gabor import GABOR_ORIENTATIONS, GABOR_SIZE, GABOR_WAVELENGTHS
from app.features.hog import HOG_BINS, HOG_BLOCK_CELLS, HOG_BLOCKS_PER_AXIS, HOG_CELLS_PER_AXIS
from app.features.shape import GRID_SIZE


VECTOR_LAYOUTS = {
    "global_hsv": {
        "summary": "Mỗi nhóm gom các điểm ảnh có sắc màu, độ bão hòa và độ sáng trong cùng khoảng. Tỷ trọng tính trên toàn vùng chim, có trọng số theo độ bão hòa.",
        "bins": JOINT_BINS,
        "regions": ["Toàn vùng chim"],
    },
    "spatial_hsv": {
        "summary": "Ảnh chim được chia thành ba dải trái, giữa và phải. Tỷ trọng màu được tính riêng trong từng dải, có trọng số theo độ bão hòa.",
        "bins": SPATIAL_BINS,
        "regions": ["Trái", "Giữa", "Phải"],
    },
    "glcm": {
        "summary": "Đo kết cấu qua các cặp điểm ảnh mức xám trong vùng chim. Mỗi đại lượng được tính theo bốn hướng rồi lấy trung bình và độ lệch chuẩn.",
        "measures": [
            ["Tương phản", "Mức chênh lệch sáng tối giữa các điểm ảnh kề nhau"],
            ["Năng lượng", "Mức tập trung của phân bố các cặp mức xám"],
            ["Đồng nhất", "Mức phổ biến của các cặp có mức xám gần nhau"],
            ["Tương quan", "Mức xám của hai điểm ảnh biến thiên cùng nhau đến đâu"],
            ["Entropy", "Mức đa dạng của các cặp mức xám"],
        ],
    },
    "gabor": {
        "summary": f"Đo họa tiết lặp theo bước sóng và góc lọc trên ảnh {GABOR_SIZE}×{GABOR_SIZE}. Mỗi bộ lọc cho trung bình và độ lệch chuẩn của độ lớn đáp ứng.",
        "wavelengths": GABOR_WAVELENGTHS,
        "angles": [round(float(angle)) for angle in np.rad2deg(GABOR_ORIENTATIONS)],
    },
    "silhouette": {
        "summary": f"Mỗi giá trị là tỷ lệ diện tích mặt nạ chim phủ trong một ô của lưới {GRID_SIZE}×{GRID_SIZE}, sau khi chuẩn hóa khung bao.",
        "grid": GRID_SIZE,
    },
    "hu": {
        "summary": "Bảy mô-men mô tả hình dạng tổng thể của mặt nạ. Các giá trị trước bước chuẩn hóa theo thư viện đã qua phép log giữ dấu.",
        "labels": [
            "Độ phân tán quanh tâm của mặt nạ (tổng hai mô-men bậc 2)",
            "Mức chênh lệch độ phân tán theo các hướng (mô-men bậc 2)",
            "Bất đối xứng của hình dạng (tổ hợp hiệu các mô-men bậc 3)",
            "Bất đối xứng của hình dạng (tổ hợp tổng các mô-men bậc 3)",
            "Tương tác giữa hai tổ hợp mô-men bậc 3",
            "Tương tác giữa mô-men bậc 2 và bậc 3",
            "Tổ hợp mô-men bậc 3 đổi dấu khi lật gương hình dạng",
        ],
    },
    "hog": {
        "summary": f"Đo độ mạnh của biến thiên sáng tối theo hướng trong từng ô. Các ô được chuẩn hóa theo khối {HOG_BLOCK_CELLS}×{HOG_BLOCK_CELLS}, nên cùng một ô có thể xuất hiện ở nhiều khối.",
        "grid": HOG_CELLS_PER_AXIS,
        "blocks": HOG_BLOCKS_PER_AXIS,
        "block_cells": HOG_BLOCK_CELLS,
        "orientations": HOG_BINS,
    },
}
