# Phụ lục kỹ thuật — mã điều phối và chi tiết lập trình


Tài liệu đối chiếu riêng, không thuộc nội dung chính Chương 4. Các đoạn mã dưới đây đã được kiểm tra với mã nguồn hiện hành.


**Đoạn mã 4.1. chi_square_distance() tính khoảng cách histogram.**

```python
def chi_square_distance(first: np.ndarray, second: np.ndarray) -> float:
    first = np.asarray(first, dtype=np.float64)
    second = np.asarray(second, dtype=np.float64)
    return float(0.5 * np.sum((first - second) ** 2 / (first + second + EPSILON)))
```

**Đoạn mã 4.2. euclidean_distance() tính norm hiệu hai vector.**

```python
def euclidean_distance(first: np.ndarray, second: np.ndarray) -> float:
    return float(np.linalg.norm(np.asarray(first, dtype=np.float64) - np.asarray(second, dtype=np.float64)))
```

**Đoạn mã 4.3. component_distances() kết hợp khoảng cách màu.**

```python
color = config.color_joint_weight * joint_color + config.color_spatial_weight * spatial_color
```

**Đoạn mã 4.4. DistanceRange.normalize() cân thang khoảng cách.**

```python
return float(np.clip(value / (self.p95 + EPSILON), 0.0, 1.0))
```

**Đoạn mã 4.5. effective_weights() tính trọng số hiệu dụng.**

```python
weights = np.asarray(
    [config.weight_color, config.weight_texture, config.weight_shape * np.clip(mask_quality, 0.0, 1.0)],
    dtype=np.float64,
)
total = float(weights.sum())
if total <= EPSILON:
    weights[:] = 1.0 / 3.0
else:
    weights /= total
return {"color": float(weights[0]), "texture": float(weights[1]), "shape": float(weights[2])}
```

**Đoạn mã 4.6. similarities() tạo điểm tổng và ba điểm nhóm.**

```python
normalized = scaling.normalize(distances)
final_distance = (
    weights["color"] * normalized.color
    + weights["texture"] * normalized.texture
    + weights["shape"] * normalized.shape
)
return (
    float(np.clip(1.0 - final_distance, 0.0, 1.0)),
    float(np.clip(1.0 - normalized.color, 0.0, 1.0)),
    float(np.clip(1.0 - normalized.texture, 0.0, 1.0)),
    float(np.clip(1.0 - normalized.shape, 0.0, 1.0)),
)
```

**Đoạn mã 4.7. rank() so sánh một ứng viên với truy vấn.**

```python
score = similarities(
    component_distances(query, candidate, self.settings),
    self.distance_scaling,
    weights,
)
```

**Đoạn mã 4.8. rank() sắp giảm dần và chọn Top-K.**

```python
ranked.sort(key=lambda item: item.similarity, reverse=True)
return ranked[: min(top_k, len(ranked))]
```