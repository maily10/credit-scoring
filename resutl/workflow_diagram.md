# Credit Scoring System - Quy Trình Hoạt Động

## Sơ Đồ Luồng Xử Lý

```mermaid
flowchart TD
    subgraph INPUT["🖥️ GIAO DIỆN WEB (Streamlit)"]
        A[("👤 Người dùng")] --> B["📝 Nhập thông tin hồ sơ"]
        B --> B1["💰 Thông tin khoản vay<br/>Credit Amount, Annuity, Goods Price"]
        B --> B2["👤 Thông tin cá nhân<br/>Tuổi, Thu nhập, Thời gian làm việc"]
        B --> B3["📊 External Scores<br/>EXT_SOURCE_1, 2, 3"]
        B --> B4["🏦 Lịch sử tín dụng<br/>Bureau, Previous Apps, POS"]
    end

    subgraph PROCESS["⚙️ XỬ LÝ DỮ LIỆU"]
        C["🔧 Input Form Component<br/>(input_form.py)"] --> D["✅ Validate Inputs<br/>Kiểm tra tính hợp lệ"]
        D --> E["🔄 Prepare Features<br/>Chuẩn hóa 30 features"]
        E --> E1["📐 Tính toán Ratios<br/>PAYMENT_RATE, CREDIT_TERM, etc."]
        E --> E2["📈 Aggregate External Sources<br/>MEAN, STD, MIN, Products"]
    end

    subgraph MODEL["🤖 MÔ HÌNH ML"]
        F["📦 Load LightGBM Model<br/>(lightgbm_optuna.pkl)"] --> G["🎯 Predict Probability<br/>Xác suất vỡ nợ (0-1)"]
        G --> H["📊 SHAP Explainer<br/>(TreeExplainer)"]
        H --> I["💡 Calculate SHAP Values<br/>Đóng góp từng feature"]
    end

    subgraph SCORE["📈 TÍNH ĐIỂM TÍN DỤNG"]
        J["🔢 Probability to FICO<br/>Chuyển đổi 0-1 → 300-850"] --> K["🏷️ Score Category<br/>Exceptional/Very Good/Good/Fair/Poor"]
        K --> L["📋 Risk Factors<br/>Approval Likelihood, Interest Rate Tier"]
    end

    subgraph OUTPUT["📊 HIỂN THỊ KẾT QUẢ"]
        M["🎨 Score Display<br/>Hiển thị điểm FICO + màu sắc"]
        N["📈 SHAP Charts<br/>Biểu đồ Feature Impact"]
        O["📊 Waterfall Chart<br/>Breakdown từng yếu tố"]
        P["💡 Recommendations<br/>Lời khuyên chi tiết"]
    end

    subgraph AI["🤖 TRỢ LÝ ẢO AI"]
        Q["💬 Gemini Service<br/>(gemini_service.py)"] --> R["🧠 Phân tích ngữ cảnh<br/>Score + SHAP + User Inputs"]
        R --> S["✍️ Tạo lời khuyên<br/>Personalized Advice"]
    end

    B1 & B2 & B3 & B4 --> C
    E1 & E2 --> F
    I --> J
    L --> M & N & O & P
    M & N & O & P --> Q
    S --> T[("📱 Kết quả cuối cùng<br/>cho người dùng")]

    style INPUT fill:#1E3A5F,stroke:#4A90D9,stroke-width:2px
    style PROCESS fill:#2D3748,stroke:#48BB78,stroke-width:2px
    style MODEL fill:#553C9A,stroke:#9F7AEA,stroke-width:2px
    style SCORE fill:#744210,stroke:#ED8936,stroke-width:2px
    style OUTPUT fill:#234E52,stroke:#38B2AC,stroke-width:2px
    style AI fill:#702459,stroke:#ED64A6,stroke-width:2px
```

---

## Chi Tiết Quy Trình

### 1️⃣ Nhập Thông Tin (Input)
| Component | File | Chức năng |
|-----------|------|-----------|
| Input Form | `input_form.py` | Thu thập 30+ features từ người dùng |
| Validation | `validate_inputs()` | Kiểm tra tính hợp lệ dữ liệu |

### 2️⃣ Xử Lý & Chuẩn Hóa (Processing)
| Component | File | Chức năng |
|-----------|------|-----------|
| Feature Preparation | `scoring_service.py` | Chuyển đổi user inputs → model features |
| Ratio Calculation | `_prepare_features()` | Tính toán các tỷ lệ (Payment Rate, Credit Term, etc.) |

### 3️⃣ Dự Đoán (Prediction)
| Component | File | Chức năng |
|-----------|------|-----------|
| LightGBM Model | `lightgbm_optuna.pkl` | Dự đoán xác suất vỡ nợ |
| SHAP Explainer | `shap_service.py` | Tính giá trị SHAP cho từng feature |

### 4️⃣ Chuyển Đổi Điểm (Scoring)
| Component | File | Chức năng |
|-----------|------|-----------|
| FICO Conversion | `settings.py` | Chuyển probability (0-1) → FICO (300-850) |
| Risk Assessment | `get_risk_factors()` | Xác định mức độ rủi ro và khuyến nghị |

### 5️⃣ Hiển Thị Kết Quả (Output)
| Component | File | Chức năng |
|-----------|------|-----------|
| Score Display | `score_display.py` | Hiển thị điểm FICO với màu sắc |
| SHAP Charts | `shap_display.py` | Biểu đồ giải thích factor impact |
| Recommendations | `explanation.py` | Lời khuyên dựa trên phân tích |

### 6️⃣ Trợ Lý Ảo AI (AI Assistant)
| Component | File | Chức năng |
|-----------|------|-----------|
| Gemini Service | `gemini_service.py` | Tích hợp Google Gemini AI |
| Chat Interface | `chat.py` | Giao diện chat với AI |

---

## Công Thức Chuyển Đổi

```
FICO Score = 850 - (probability × 550)
```

| FICO Range | Category | Risk Level |
|------------|----------|------------|
| 800-850 | Exceptional | Very Low |
| 740-799 | Very Good | Low |
| 670-739 | Good | Moderate |
| 580-669 | Fair | High |
| 300-579 | Poor | Very High |
