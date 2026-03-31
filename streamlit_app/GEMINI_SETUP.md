# 🤖 Gemini AI Integration Setup

## 📋 Tổng quan

Đã tích hợp **Gemini 2.0 Flash Experimental** vào Credit Scoring System để cung cấp:
- 🤖 AI-powered explanations
- 💬 Interactive chat assistant  
- 🎯 Personalized recommendations
- 📊 Feature impact analysis

---

## 🔑 Lấy Gemini API Key

### Bước 1: Truy cập Google AI Studio
1. Đi tới: https://aistudio.google.com/app/apikey
2. Đăng nhập bằng Google account
3. Click **"Create API Key"**
4. Chọn project hoặc tạo project mới
5. Copy API key

### Bước 2: Setup API Key

#### **Cách 1: Environment Variable (Khuyến nghị)**
```bash
# Windows (CMD)
set GEMINI_API_KEY=your_api_key_here

# Windows (PowerShell)
$env:GEMINI_API_KEY="your_api_key_here"

# Linux/Mac
export GEMINI_API_KEY=your_api_key_here
```

#### **Cách 2: .env File**
Tạo file `.env` trong thư mục `streamlit_app/`:
```env
GEMINI_API_KEY=your_api_key_here
```

---

## 🚀 Cài đặt Dependencies

```bash
pip install google-generativeai>=0.3.0
```

Hoặc:
```bash
cd streamlit_app
pip install -r requirements.txt
```

---

## ✅ Kiểm tra Setup

### Test Gemini Connection
Tạo file `test_gemini.py`:
```python
import os
from app.services.gemini_service import gemini_service

# Test initialization
print("Testing Gemini API...")
success = gemini_service.initialize()

if success:
    print("✓ Gemini initialized successfully!")
    
    # Test chat
    response = gemini_service.chat("Hello, can you help me understand credit scores?")
    print(f"\nAI Response:\n{response}")
else:
    print("✗ Gemini initialization failed")
    print("Check your API key and internet connection")
```

Chạy:
```bash
cd streamlit_app
python test_gemini.py
```

---

## 🎯 Các tính năng đã tích hợp

### 1. **Analysis Page - Ask AI Buttons**
- **Tab "Feature Impact"**: Giải thích top risk factors
- **Tab "Score Breakdown"**: Giải thích cách tính điểm
- **Tab "Recommendations"**: Generate personalized tips

### 2. **AI Assistant Page - Full Chat**
- Contextual responses dựa trên user's score
- SHAP values integration
- Quick action buttons
- Chat history

### 3. **Sidebar AI Status**
- 🤖 AI Assistant: Active (Gemini connected)
- 🤖 AI Assistant: Offline (No API key/error)

---

## 💬 Cách sử dụng

### Ask AI trong Analysis
1. Đi tới **Analysis** page
2. Click nút **"🤖 Ask AI"** trong bất kỳ tab nào
3. AI sẽ phân tích và giải thích dựa trên SHAP values

### Chat với AI Assistant
1. Đi tới **AI Assistant** page
2. Nhập câu hỏi vào chat box
3. Hoặc click các quick action buttons

### Câu hỏi gợi ý:
- "How can I reduce my risk score?"
- "Why is my External Score 2 important?"
- "What does PAYMENT_RATE affect my score?"
- "Give me a detailed plan to improve my credit"

---

## 🔧 Troubleshooting

### ❌ "Warning: Gemini API key not found"
**Giải pháp:**
- Kiểm tra API key đã set chưa: `echo %GEMINI_API_KEY%` (Windows)
- Restart terminal sau khi set env variable
- Hoặc dùng .env file

### ❌ "Error initializing Gemini"
**Giải pháp:**
- Kiểm tra internet connection
- Verify API key còn valid: https://aistudio.google.com/app/apikey
- Check package: `pip show google-generativeai`

### ❌ API Rate Limit
Gemini Free Tier:
- 15 requests/minute
- 1500 requests/day
- 1 million tokens/day

**Giải pháp:**
- Nâng cấp lên paid plan
- Giảm số lần gọi API
- Cache responses

### ❌ Responses quá chậm
**Giải pháp:**
- Đang dùng `gemini-2.0-flash-exp` (fastest)
- Fallback to `gemini-2.0-flash` nếu exp không available
- Reduce prompt length

---

## 📊 API Usage Monitoring

Check usage tại: https://aistudio.google.com/app/apikey

**Best Practices:**
1. Set API key qua environment variable (an toàn hơn)
2. Không commit API key vào git
3. Monitor usage regularly
4. Use caching cho repeated queries

---

## 🎨 Customization

### Thay đổi Model
Edit `gemini_service.py`:
```python
# Current: gemini-2.0-flash-exp (fastest, experimental)
self.model = genai.GenerativeModel('gemini-2.0-flash-exp')

# Options:
# - gemini-2.0-flash (stable, fast)
# - gemini-1.5-flash (older, stable)
# - gemini-1.5-pro (more accurate, slower)
```

### Customize System Prompt
Edit `system_prompt` in `gemini_service.py` để thay đổi AI personality/behavior.

### Add More AI Features
Example - Auto-generate improvement plan:
```python
# In gemini_service.py
def generate_improvement_plan(self, score, shap_values):
    prompt = f"Create a 30-day improvement plan for FICO {score}..."
    return self.model.generate_content(prompt).text
```

---

## 🔐 Security Notes

⚠️ **QUAN TRỌNG:**
- **KHÔNG** commit API key vào git
- **KHÔNG** share API key publicly
- Thêm `.env` vào `.gitignore`
- Rotate API keys định kỳ
- Monitor unusual usage

---

## 📚 Resources

- [Gemini API Docs](https://ai.google.dev/docs)
- [Google AI Studio](https://aistudio.google.com/)
- [Rate Limits](https://ai.google.dev/pricing)
- [Best Practices](https://ai.google.dev/docs/best_practices)

---

## ✨ Examples

### Example 1: Feature Explanation
```python
# User clicks "Ask AI" on External Score 2
AI Response: "External Score 2 has the highest impact on your credit score 
because it represents your credit bureau rating. A score of 0.50 is average. 
To improve this, focus on: 1) Paying bills on time, 2) Reducing credit 
utilization, 3) Not applying for multiple credits at once..."
```

### Example 2: Improvement Tips
```python
# User: "How can I improve my score?"
AI Response: "Based on your current FICO score of 635 (Fair), here's a 
personalized plan:
1. Reduce loan amount from $500k to $350k (-15% risk)
2. Improve External Score 2 from 0.5 to 0.7 (-25% risk)
3. Increase employment tenure to 3+ years (-8% risk)
Expected improvement: 635 → 720 (Good) in 6-12 months"
```

---

**Last Updated:** December 11, 2025
