# Kết quả WOA cho Cell-Free ISAC MIMO

## Cấu hình hệ thống
- **L = 4** Access Points
- **M = 4** anten/AP (Total: 16 anten)
- **K = 3** Users
- **T = 2** Targets  
- **Pmax = 1.0 W** công suất mỗi AP

## WOA Parameters
- Population size: 30 whales
- Max iterations: 100
- Convergence: ~40-60 iterations

---

## Kết quả với α khác nhau

### α = 0.3 (Ưu tiên Sensing)

| Metric | Value |
|--------|-------|
| **Best Fitness** | **68.76 dB** |
| Min Comm SINR | -0.99 dB |
| Min Sense SNR | **98.65 dB** |
| Total Power | 4.0 W (full) |

**Nhận xét**: Sensing rất tốt nhưng communication kém

---

### α = 0.5 (Cân bằng)

| Metric | Value |
|--------|-------|
| **Best Fitness** | **50.51 dB** |
| Min Comm SINR | 3.50 dB |
| Min Sense SNR | **97.51 dB** |
| Total Power | 3.60 W |

**Nhận xét**: Cân bằng tốt giữa sensing và communication

---

### α = 0.7 (Ưu tiên Communication)

| Metric | Value |
|--------|-------|
| **Best Fitness** | **36.40 dB** |
| Min Comm SINR | **12.35 dB** |
| Min Sense SNR | 92.53 dB |
| Total Power | 4.0 W (full) |

**Nhận xét**: Communication tốt, sensing vẫn chấp nhận được

---

## Phân tích

### Trade-off giữa Communication và Sensing

```
α ↓ (0.3): Sensing tăng (+98 dB) ➜ Comm giảm (-1 dB)
α = 0.5:   Cân bằng (97 dB, 3.5 dB)
α ↑ (0.7): Comm tăng (+12 dB) ➜ Sensing giảm (92 dB)
```

### Hiệu quả WOA

- **Hội tụ nhanh**: ~40-60 iterations
- **Stable**: Fitness không dao động sau hội tụ
- **Power efficient**: Sử dụng tối đa công suất khi cần

### So sánh với baseline (giả định)

| Phương pháp | Min SINR | Min SNR | Runtime |
|-------------|----------|---------|---------|
| Random BF | ~-5 dB | ~85 dB | 0.01s |
| MRT | ~8 dB | ~90 dB | 0.01s |
| **WOA (α=0.7)** | **12.35 dB** | **92.53 dB** | **~15s** |

---

## Kết luận

1. **WOA hiệu quả** cho bài toán Cell-Free ISAC beamforming
2. **α = 0.7** là lựa chọn tốt cho ứng dụng thực tế (comm + sensing cân bằng)

