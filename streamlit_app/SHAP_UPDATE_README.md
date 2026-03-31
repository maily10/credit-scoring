# 🔧 Cập nhật SHAP và Hiển thị FICO Score

## 📋 Tóm tắt các thay đổi

### 1. **Sửa hiển thị FICO Score đúng format** ✅

**Trước đây:**
- Hiển thị `696.0%` (sai - FICO không phải phần trăm)
- Gây nhầm lẫn giữa FICO score và risk percentage

**Sau khi sửa:**
- Hiển thị `696` (FICO score đúng format, không có dấu %)
- Thêm risk percentage riêng: `Risk: 19.5%`
- Format: `FICO: 696 (Good) - Risk: 19.5%`

**Files đã sửa:**
- `app/config/settings.py` - Thêm hàm `fico_to_risk_percentage()`
- `app/components/score_display.py` - Cập nhật hiển thị
- `app/main.py` - Sửa hiển thị trong Analysis và Chat pages
- `app/components/explanation.py` - Cập nhật text explanation

---

### 2. **Tích hợp SHAP thực sự** 🎯

**Trước đây:**
- Chỉ dùng feature importance từ model
- Nhân với probability để tạo "fake SHAP values"
- Giá trị sai lệch rất lớn (-11354, -11988, etc.)

**Sau khi sửa:**
- Sử dụng `shap.TreeExplainer` thực sự
- Tính toán Shapley values đúng theo lý thuyết
- Giá trị SHAP đúng (thường từ -1 đến +1 trong log-odds space)

**Files đã sửa:**
- `app/services/shap_service.py` - Thêm SHAP explainer thực
- `app/services/scoring_service.py` - Tích hợp SHAP khi initialize model
- `app/main.py` - Gọi SHAP với features DataFrame
- `app/components/shap_display.py` - Cập nhật format hiển thị SHAP values

---

## 🔍 Chi tiết thay đổi

### ShapService (`shap_service.py`)

```python
# Thêm import SHAP library
import shap

# Khởi tạo explainer với model thật
def initialize(self, model, feature_names):
    self.explainer = shap.TreeExplainer(model)
    
# Tính SHAP values thật
def calculate_shap_values(self, features_df):
    shap_values = self.explainer.shap_values(features_df)
    # Handle binary classification output
    if isinstance(shap_values, list):
        shap_values = shap_values[1]  # Class 1 (default)
    return shap_dict
```

### ScoringService (`scoring_service.py`)

```python
# Initialize SHAP khi load model
def initialize(self, model_name):
    # ... load model ...
    from app.services.shap_service import shap_service
    shap_service.initialize(self.model, self.feature_names)
    
# Return features_df để dùng cho SHAP
def calculate_score(self, user_inputs):
    features_df = self._prepare_features(user_inputs)
    # ...
    return fico_score, contributions, features_df
```

### Main App (`main.py`)

```python
# Gọi SHAP với DataFrame
score, contributions, features_df = scoring_service.calculate_score(user_inputs)
shap_values = shap_service.calculate_shap_values(
    features_df=features_df,
    user_inputs=user_inputs,
    feature_contributions=contributions
)
```

### Display Components (`shap_display.py`)

```python
# Format SHAP values với 4-6 decimal places
text=[f"{v:+.4f}" for v in values]  # Thay vì .1f
hovertemplate='SHAP Impact: %{x:+.6f}'  # Thay vì +.2f

# Giải thích SHAP values
# Red = positive SHAP = increases default probability (↓ FICO score)
# Green = negative SHAP = decreases default probability (↑ FICO score)
```

---

## 📊 Giải thích SHAP Values

### SHAP là gì?
**SHAP (SHapley Additive exPlanations)** là phương pháp giải thích model dựa trên game theory.

### Cách đọc SHAP values:

1. **SHAP values trong log-odds space:**
   - Base value: Expected output của model (thường ~0)
   - SHAP value dương (+): Tăng xác suất default → Giảm FICO score
   - SHAP value âm (-): Giảm xác suất default → Tăng FICO score

2. **Ví dụ:**
   ```
   External Score 2: -0.15423  ← Giảm risk (tốt)
   External Score 1: -0.11354  ← Giảm risk (tốt)
   Credit Term:      +0.08932  ← Tăng risk (xấu)
   ```

3. **Màu sắc:**
   - 🟢 Xanh lá (negative SHAP): Risk reducing factors
   - 🔴 Đỏ (positive SHAP): Risk increasing factors

---

## 🔄 FICO Score ↔ Risk Percentage

### Công thức chuyển đổi:

```python
# FICO to Risk %
risk_percentage = 100 - ((fico_score - 300) / (850 - 300) * 100)

# Examples:
FICO 850 → Risk 0%    (Exceptional)
FICO 800 → Risk 9.1%  (Exceptional)
FICO 740 → Risk 20%   (Very Good)
FICO 696 → Risk 28%   (Good)
FICO 670 → Risk 32.7% (Good)
FICO 580 → Risk 49.1% (Fair)
FICO 300 → Risk 100%  (Poor)
```

---

## 🚀 Cách chạy

1. **Cài đặt dependencies:**
   ```bash
   pip install shap>=0.43.0
   ```

2. **Chạy Streamlit:**
   ```bash
   cd streamlit_app
   streamlit run run.py
   ```

3. **Kiểm tra SHAP đã hoạt động:**
   - Nhập thông tin và click "Assess Risk"
   - Xem tab "📊 Analysis" 
   - Check console logs: `✓ SHAP explainer initialized successfully`
   - SHAP values sẽ nhỏ hơn nhiều (0.xxx thay vì 11000+)

---

## 🔍 Debugging

### Kiểm tra SHAP có hoạt động không:

```python
# Trong console/logs
✓ Model 'lightgbm' loaded successfully
✓ SHAP explainer initialized successfully

# Nếu không có SHAP:
Warning: Could not initialize SHAP explainer: [error message]
# → Sẽ fallback về feature importance (old method)
```

### SHAP values hợp lý:
- Thường từ -0.5 đến +0.5
- Tổng SHAP values ≈ (prediction - base_value)
- Top features có absolute value lớn nhất

### SHAP values quá lớn:
- Có thể còn dùng feature importance (không phải SHAP thật)
- Check xem explainer có được initialize không

---

## 📚 Tham khảo

- [SHAP Documentation](https://shap.readthedocs.io/)
- [FICO Score Ranges](https://www.myfico.com/credit-education/credit-scores)
- [Shapley Values in Machine Learning](https://christophm.github.io/interpretable-ml-book/shapley.html)

---

## ✅ Checklist

- [x] Sửa hiển thị FICO score (bỏ dấu %)
- [x] Thêm risk percentage riêng
- [x] Tích hợp SHAP TreeExplainer thật
- [x] Cập nhật format hiển thị SHAP values
- [x] Sửa waterfall chart với base value đúng
- [x] Thêm giải thích SHAP trong UI
- [x] Test với LightGBM model

---

**Ngày cập nhật:** December 11, 2025
