# CÁCH ĐẶT BASE SCORE TRONG HỆ THỐNG FICO

## **1. Khái niệm Base Score**

**Base Score (S₀)** là điểm neo (anchor point) - điểm tham chiếu tại một xác suất cụ thể.

### **Ví dụ thực tế:**
```
Nếu chọn: Base Score = 575 tại probability = 50%
→ Khách hàng có xác suất vỡ nợ 50% sẽ có điểm FICO = 575
```

---

## **2. Cách đặt Base Score - 3 phương pháp**

### **Phương pháp A: Chọn điểm giữa (Đang dùng)**
```python
# Dùng trung bình của thang điểm
Base_Score = (SCORE_MIN + SCORE_MAX) / 2
            = (300 + 850) / 2
            = 575
```

**Ý nghĩa:**
- Điểm 575 là điểm giữa thang FICO (300-850)
- Tương ứng với p = 50% (odds = 1)
- Cân bằng giữa "tốt" và "xấu"

---

### **Phương pháp B: Theo phân phối thực tế**

```python
# Nếu trong dữ liệu huấn luyện:
# Trung vị xác suất vỡ nợ = 0.08 (8%)

p_median = 0.08
odds_median = (1 - p_median) / p_median = 11.5

# Đặt Base Score = 700 tại p = 8%
Base_Score = 700
```

**Ý nghĩa:**
- Căn cứ vào phân phối thực tế của khách hàng
- Khách hàng điển hình (median) có điểm 700
- Phù hợp với thực tế: đa số khách hàng "Good" credit

---

### **Phương pháp C: Theo chiến lược kinh doanh**

```python
# Ngân hàng muốn: 
# - 20% khách hàng top (p < 5%) → Score > 740 (Very Good)
# - 50% khách hàng trung bình (p = 10-20%) → Score 580-670 (Fair)

# Đặt Base Score để phù hợp phân khúc mục tiêu
Base_Score = 650  # Tại p = 15%
```

---

## **3. Công thức đầy đủ với Base Score**

### **Step 1: Tính Factor từ PDO**
```python
PDO = 41.4  # Điểm tăng khi odds tăng gấp đôi
Factor = PDO / ln(2) = 41.4 / 0.693 = 59.78
```

### **Step 2: Tính Score**
```python
def probability_to_fico_with_base(p, base_score=575):
    """
    Args:
        p: Xác suất vỡ nợ (0-1)
        base_score: Điểm chuẩn tại p=0.5
    
    Returns:
        FICO score (300-850)
    """
    Factor = 59.78
    
    # Tính odds (tránh chia cho 0)
    if p >= 0.999:
        return 300  # Minimum score
    if p <= 0.001:
        return 850  # Maximum score
    
    odds = (1 - p) / p
    
    # Điểm = Base + Factor × ln(odds)
    score = base_score + Factor * np.log(odds)
    
    # Giới hạn trong [300, 850]
    return int(max(300, min(850, score)))
```

---

## **4. Ví dụ cụ thể - Ảnh hưởng của Base Score**

### **Với Base_Score = 575 (p=50%)**

| Probability | Odds | ln(odds) | Score Calculation | FICO |
|------------|------|----------|-------------------|------|
| 0.01 (1%)  | 99   | 4.595    | 575 + 59.78×4.595 | **850** |
| 0.08 (8%)  | 11.5 | 2.442    | 575 + 59.78×2.442 | **721** |
| 0.20 (20%) | 4    | 1.386    | 575 + 59.78×1.386 | **658** |
| 0.50 (50%) | 1    | 0        | 575 + 59.78×0     | **575** |
| 0.80 (80%) | 0.25 | -1.386   | 575 + 59.78×(-1.386) | **492** |
| 0.99 (99%) | 0.01 | -4.605   | 575 + 59.78×(-4.605) | **300** |

### **Với Base_Score = 700 (p=8%)**

| Probability | Score với Base=575 | Score với Base=700 |
|------------|--------------------|--------------------|
| 1%         | 850                | **850** (cap max)  |
| 5%         | 754                | **879** → 850      |
| 8%         | 721                | **846** → 846      |
| 20%        | 658                | **783**            |
| 50%        | 575                | **700**            |
| 80%        | 492                | **617**            |

**Nhận xét:**
- Base cao → Điểm cao hơn cho cùng xác suất
- Base = 700: Người có p=50% được 700 điểm (thay vì 575)
- Phù hợp khi muốn "khoan hồng" hơn với khách hàng

---

## **5. Code hiện tại vs Code chuẩn**

### **Code hiện tại (Linear):**
```python
# e:\20251\da\streamlit_app\app\config\settings.py (dòng 76-84)
def probability_to_fico(cls, probability: float) -> int:
    fico_score = 850 - (probability * 550)
    return int(fico_score)
```

**Không có base score rõ ràng, công thức tuyến tính đơn giản**

### **Code chuẩn FICO (Logarithmic):**
```python
def probability_to_fico_pdo(probability: float, 
                             base_score: int = 575,
                             pdo: float = 41.4) -> int:
    """
    Args:
        base_score: Điểm chuẩn (mặc định 575 tại p=50%)
        pdo: Points to Double Odds (mặc định 41.4)
    """
    factor = pdo / np.log(2)
    
    if probability >= 0.999:
        return 300
    if probability <= 0.001:
        return 850
    
    odds = (1 - probability) / probability
    score = base_score + factor * np.log(odds)
    
    return int(max(300, min(850, score)))
```

**Có base score = 575, sử dụng logarithm để phản ánh phi tuyến**

---

## **6. Khuyến nghị cho dự án**

### **Nếu muốn chuẩn FICO thực tế:**

```python
# Thay thế settings.py dòng 76-84
@classmethod
def probability_to_fico(cls, probability: float) -> int:
    """Convert using PDO method (industry standard)"""
    BASE_SCORE = 575  # Điểm tại p=50%
    PDO = 41.4        # Points to Double Odds
    
    factor = PDO / np.log(2)
    
    if probability >= 0.999:
        return cls.SCORE_MIN
    if probability <= 0.001:
        return cls.SCORE_MAX
    
    odds = (1 - probability) / probability
    score = BASE_SCORE + factor * np.log(odds)
    
    return int(max(cls.SCORE_MIN, min(cls.SCORE_MAX, score)))
```

### **Nếu giữ đơn giản (linear):**
Giữ nguyên code hiện tại, nhưng hiểu rằng:
- **Base ngầm định = 575** (tại p=0.5)
- Đơn giản, dễ giải thích
- Ít chính xác hơn phương pháp PDO

---

## **7. Tóm tắt**

| Câu hỏi | Trả lời |
|---------|---------|
| **Base Score là gì?** | Điểm neo tại một xác suất cụ thể (thường p=50%) |
| **Tại sao chọn 575?** | Trung bình của thang 300-850 |
| **Cách thay đổi base?** | Thay `BASE_SCORE = 575` thành giá trị khác |
| **Khi nào đổi base?** | Khi muốn điều chỉnh độ "khoan hồng" của hệ thống |
| **PDO là gì?** | Số điểm tăng khi tỷ lệ không vỡ nợ tăng gấp đôi |

---

**🎯 Kết luận:**
- **Base Score = 575** là điểm chuẩn tại xác suất 50%
- Có thể thay đổi base để phù hợp chiến lược kinh doanh
- Phương pháp PDO (logarithmic) chuẩn hơn linear mapping
