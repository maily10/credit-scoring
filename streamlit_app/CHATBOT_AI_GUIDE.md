# 🤖 HƯỚNG DẪN CHI TIẾT CHATBOT AI TRONG STREAMLIT APP

## 📋 MỤC LỤC
1. [Tổng quan Hệ thống](#1-tổng-quan-hệ-thống)
2. [Kiến trúc Chatbot AI](#2-kiến-trúc-chatbot-ai)
3. [Cách thức Hoạt động](#3-cách-thức-hoạt-động)
4. [Tích hợp Gemini API](#4-tích-hợp-gemini-api)
5. [Luồng Dữ liệu](#5-luồng-dữ-liệu)
6. [Các Tính năng](#6-các-tính-năng)
7. [Cài đặt và Sử dụng](#7-cài-đặt-và-sử-dụng)
8. [Tùy chỉnh và Mở rộng](#8-tùy-chỉnh-và-mở-rộng)

---

## 1. TỔNG QUAN HỆ THỐNG

### 1.1. Chatbot AI là gì?
**Chatbot AI trong Credit Scoring System** là trợ lý ảo thông minh được tích hợp vào ứng dụng Streamlit, giúp người dùng:
- 💬 Hỏi đáp về điểm tín dụng và đánh giá rủi ro
- 📊 Hiểu rõ các yếu tố ảnh hưởng đến điểm số
- 🎯 Nhận tư vấn cá nhân hóa để cải thiện hồ sơ tín dụng
- 💡 Được giải thích các khái niệm tài chính phức tạp

### 1.2. Công nghệ sử dụng
- **AI Model**: Google Gemini 2.5 Flash / 2.0 Flash Experimental
- **Framework**: Streamlit (Python web app)
- **NLP**: Google Generative AI
- **Context-Aware**: Tích hợp SHAP values và dữ liệu người dùng

### 1.3. Vị trí trong hệ thống
```
Credit Scoring System
├── 🎯 Risk Assessment (Đánh giá rủi ro)
├── 📊 Analysis (Phân tích SHAP)
└── 💬 AI Assistant (Chatbot AI) ⭐
    ├── Chat Interface
    ├── Quick Actions
    └── Context-Aware Responses
```

---

## 2. KIẾN TRÚC CHATBOT AI

### 2.1. Cấu trúc thư mục
```
streamlit_app/
├── app/
│   ├── components/
│   │   └── chat.py                 # 🎨 UI Component của Chatbot
│   ├── services/
│   │   └── gemini_service.py       # 🧠 Xử lý AI Logic
│   └── main.py                     # 🚀 Entry point chính
├── .env                            # 🔑 API Keys
├── requirements.txt                # 📦 Dependencies
└── GEMINI_SETUP.md                # 📚 Hướng dẫn setup
```

### 2.2. Các thành phần chính

#### A. **UI Component** (`chat.py`)
**Chức năng:**
- Hiển thị giao diện chat
- Quản lý lịch sử tin nhắn
- Xử lý input/output từ người dùng
- Render quick action buttons

**Key Functions:**
```python
render_chat_section()        # Main chat UI
render_chat_message()        # Hiển thị từng tin nhắn
add_quick_question()         # Xử lý câu hỏi nhanh
generate_mock_response()     # Fallback khi không có API
```

#### B. **AI Service** (`gemini_service.py`)
**Chức năng:**
- Khởi tạo và quản lý Gemini API
- Xử lý chat messages
- Generate explanations và tips
- Context management

**Key Functions:**
```python
initialize()                      # Khởi tạo Gemini
chat(message, context)            # Xử lý chat chính
generate_score_explanation()      # Giải thích điểm số
generate_improvement_tips()       # Đề xuất cải thiện
```

#### C. **Main Application** (`main.py`)
**Chức năng:**
- Khởi tạo Streamlit app
- Routing giữa các pages
- Quản lý session state

---

## 3. CÁCH THỨC HOẠT ĐỘNG

### 3.1. Quy trình Chat cơ bản

```
[User Input] 
    ↓
[Chat Component nhận message]
    ↓
[Thu thập Context từ Session State]
    ├── Risk Score
    ├── SHAP Values
    ├── User Inputs
    └── Feature Contributions
    ↓
[Gửi đến Gemini Service]
    ├── Initialize Gemini (nếu chưa)
    ├── Build Prompt với Context
    └── Call Gemini API
    ↓
[Nhận Response từ AI]
    ↓
[Display Response trong Chat UI]
    ↓
[Lưu vào Chat History]
```

### 3.2. Chi tiết từng bước

#### **Bước 1: User Input**
```python
# Trong chat.py
user_input = st.text_input(
    "Type your message...",
    key="chat_input",
    placeholder="Ask about your risk score, tips for improvement, etc."
)
```

#### **Bước 2: Collect Context**
```python
# Thu thập dữ liệu từ session state
context = {
    "score": st.session_state.get("risk_score", 30),
    "category": st.session_state.get("category", "Unknown"),
    "shap_values": st.session_state.get("shap_values", {}),
    "user_inputs": st.session_state.get("user_inputs", {})
}
```

#### **Bước 3: Process với Gemini**
```python
# Gọi Gemini service
ai_response = gemini_service.chat(user_input, context)
```

#### **Bước 4: Display Response**
```python
# Thêm vào chat history
st.session_state.chat_messages.append({
    "role": "assistant",
    "content": ai_response,
    "timestamp": datetime.now().strftime("%H:%M")
})
```

---

## 4. TÍCH HỢP GEMINI API

### 4.1. Setup API Key

#### Cách 1: Environment Variable (Khuyến nghị)
```bash
# Windows CMD
set GOOGLE_API_KEY=your_api_key_here

# Windows PowerShell
$env:GOOGLE_API_KEY="your_api_key_here"

# Linux/Mac
export GOOGLE_API_KEY=your_api_key_here
```

#### Cách 2: File .env
```env
# Tạo file .env trong streamlit_app/
GOOGLE_API_KEY=AIzaSy...your_key_here
GEMINI_API_KEY=AIzaSy...your_key_here  # Fallback
```

### 4.2. Khởi tạo Gemini trong Code

```python
# gemini_service.py
class GeminiService:
    def __init__(self, api_key: Optional[str] = None):
        # Lấy API key từ env hoặc parameter
        self.api_key = api_key or os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY")
        self.model = None
        self._initialized = False
        
    def initialize(self) -> bool:
        """Khởi tạo Gemini model"""
        if not self.api_key:
            print("Warning: API key not found")
            return False
        
        try:
            import google.generativeai as genai
            genai.configure(api_key=self.api_key)
            
            # Sử dụng Gemini 2.5 Flash (nhanh nhất)
            self.model = genai.GenerativeModel('gemini-2.5-flash')
            self._initialized = True
            return True
            
        except Exception as e:
            # Fallback to 2.0 flash experimental
            self.model = genai.GenerativeModel('gemini-2.0-flash-exp')
            self._initialized = True
            return True
```

### 4.3. System Prompt (Personality)

```python
self.system_prompt = """
Bạn là một Chuyên gia Tư vấn Rủi ro Tín dụng AI được tích hợp trong 
Hệ thống Chấm điểm Tín dụng.

Vai trò của bạn:
1. Giải thích điểm rủi ro tín dụng bằng ngôn ngữ đơn giản
2. Đưa ra lời khuyên cá nhân hóa dựa trên hồ sơ người dùng
3. Đề xuất các bước hành động cụ thể để giảm rủi ro
4. Trả lời câu hỏi về tín dụng, vay vốn và tài chính
5. Giải thích tầm quan trọng của các yếu tố

Luôn luôn:
- Hữu ích và mang tính xây dựng
- Chính xác với thông tin tài chính
- Rõ ràng về các yếu tố có tác động lớn nhất
- Cụ thể với các khuyến nghị
- Chuyên nghiệp nhưng thân thiện

**QUAN TRỌNG: Luôn trả lời bằng tiếng Việt.**
"""
```

---

## 5. LUỒNG DỮ LIỆU

### 5.1. Session State Management

Streamlit sử dụng **Session State** để lưu trữ dữ liệu giữa các lần tương tác:

```python
# Khởi tạo session state (trong main.py)
def initialize_session_state():
    if "risk_score" not in st.session_state:
        st.session_state.risk_score = None
    if "shap_values" not in st.session_state:
        st.session_state.shap_values = None
    if "chat_messages" not in st.session_state:
        st.session_state.chat_messages = []
    if "user_inputs" not in st.session_state:
        st.session_state.user_inputs = {}
```

### 5.2. Context Passing

**Context được build từ nhiều nguồn:**

```python
# Trong chat.py
context = {
    # 1. ĐIỂM SỐ RỦI RO
    "score": st.session_state.get("risk_score", 30),
    "category": Settings.get_score_category(score),
    "risk_percentage": Settings.fico_to_risk_percentage(score),
    
    # 2. SHAP VALUES (giải thích ML model)
    "shap_values": st.session_state.get("shap_values", {}),
    # Example: {"EXT_SOURCE_2": -15.3, "PAYMENT_RATE": 8.2, ...}
    
    # 3. USER INPUTS (thông tin người dùng)
    "user_inputs": st.session_state.get("user_inputs", {}),
    # Example: {"annual_income": 150000, "credit_amount": 500000, ...}
    
    # 4. FEATURE CONTRIBUTIONS
    "feature_contributions": st.session_state.get("feature_contributions", {})
}
```

### 5.3. Prompt Building

**Gemini nhận prompt có cấu trúc:**

```python
def _build_chat_prompt(self, message: str, context: Dict) -> str:
    """
    Build prompt kết hợp:
    - System Prompt (personality)
    - User Context (score, factors)
    - User Message (câu hỏi)
    """
    
    context_str = f"""
ĐÁNH GIÁ HIỆN TẠI:
- Điểm FICO: {int(context['score'])}
- Phân loại: {context['category']}
- Mức độ rủi ro: {context['risk_percentage']:.1f}%

CÁC YẾU TỐ TĂNG RỦI RO:
{self._format_factors(top_risk_factors)}

CÁC YẾU TỐ GIẢM RỦI RO:
{self._format_factors(top_protective_factors)}
"""
    
    prompt = f"""
{self.system_prompt}

{context_str}

TIN NHẮN CỦA NGƯỜI DÙNG: {message}

Cung cấp câu trả lời hữu ích, cụ thể và có thể thực hiện được 
bằng tiếng Việt.
"""
    
    return prompt
```

---

## 6. CÁC TÍNH NĂNG

### 6.1. Interactive Chat

**Giao diện Chat đầy đủ:**
- 💬 Text input với placeholder hướng dẫn
- 📤 Send button để gửi tin nhắn
- 📜 Scrollable chat history
- ⏰ Timestamp cho mỗi tin nhắn
- 🎨 Styled messages (user vs AI)

```python
# UI Components
st.text_input("Type your message...", 
              placeholder="Ask about your risk score...")
st.button("Send 📤")
```

### 6.2. Quick Action Buttons

**3 nút câu hỏi nhanh:**

```python
col1, col2, col3 = st.columns(3)

with col1:
    if st.button("📉 Làm sao giảm rủi ro?"):
        # Pre-defined question
        add_quick_question("Làm thế nào để giảm điểm rủi ro của tôi?")

with col2:
    if st.button("📊 Giải thích điểm của tôi"):
        add_quick_question("Bạn có thể giải thích các yếu tố nào đang ảnh hưởng?")

with col3:
    if st.button("💡 Thực hành tốt nhất"):
        add_quick_question("Các phương pháp tốt nhất để duy trì hồ sơ rủi ro thấp?")
```

### 6.3. Context-Aware Responses

**AI hiểu và phản hồi dựa trên:**

1. **Current Risk Score**
```python
if score < 25:
    "Bạn có hồ sơ rủi ro thấp, đủ điều kiện cho điều khoản ưu đãi"
elif score < 50:
    "Hồ sơ rủi ro trung bình, có thể cải thiện để được điều kiện tốt hơn"
else:
    "Có cơ hội giảm rủi ro, tập trung vào các khuyến nghị sau"
```

2. **Top Risk Factors**
```python
# AI biết yếu tố nào đang làm tăng/giảm rủi ro
top_increasing_factors = [
    ("PAYMENT_RATE", 12.5),     # Tỷ lệ thanh toán cao
    ("DAYS_EMPLOYED", -8.3)      # Thời gian làm việc ngắn
]
```

3. **User Profile**
```python
# AI có thông tin cá nhân hóa
{
    "annual_income": 150000,
    "credit_amount": 500000,
    "age": 35,
    "employment_length": 3
}
```

### 6.4. Fallback Mechanism

**Khi không có API key hoặc lỗi:**

```python
def generate_mock_response(user_input: str) -> str:
    """Generate local response without API"""
    
    if "reduce" in user_input.lower():
        return "Để giảm rủi ro: 1) Tăng thu nhập, 2) Giảm số tiền vay..."
    
    elif "explain" in user_input.lower():
        return "Điểm số của bạn được tính dựa trên..."
    
    else:
        return "Tôi có thể giúp bạn với: giảm rủi ro, giải thích điểm số..."
```

---

## 7. CÀI ĐẶT VÀ SỬ DỤNG

### 7.1. Cài đặt Dependencies

```bash
# 1. Navigate to streamlit_app folder
cd e:\20251\da\streamlit_app

# 2. Install packages
pip install streamlit
pip install google-generativeai
pip install python-dotenv

# Hoặc install tất cả từ requirements.txt
pip install -r requirements.txt
```

### 7.2. Setup API Key

#### Lấy Gemini API Key:
1. Truy cập: https://aistudio.google.com/app/apikey
2. Đăng nhập Google account
3. Click "Create API Key"
4. Copy key

#### Cấu hình:
```bash
# Tạo file .env trong streamlit_app/
echo GOOGLE_API_KEY=your_api_key_here > .env

# Hoặc set environment variable
set GOOGLE_API_KEY=your_api_key_here
```

### 7.3. Chạy ứng dụng

```bash
# Từ thư mục streamlit_app
streamlit run run.py

# Hoặc
cd app
streamlit run main.py
```

### 7.4. Sử dụng Chatbot

#### **Bước 1: Access AI Assistant Page**
```
1. Mở trình duyệt: http://localhost:8501
2. Sidebar → Chọn "💬 AI Assistant"
```

#### **Bước 2: Đảm bảo có Context**
```
- Trước tiên vào "🎯 Risk Assessment"
- Nhập thông tin và tính điểm
- Sau đó vào "💬 AI Assistant"
→ AI sẽ có context đầy đủ để tư vấn
```

#### **Bước 3: Chat với AI**
```
Option 1: Nhập câu hỏi vào text box
Option 2: Click quick action buttons
Option 3: Hỏi follow-up questions
```

### 7.5. Test Connection

```python
# Tạo file test_chatbot.py
from app.services.gemini_service import gemini_service

# Test initialize
success = gemini_service.initialize()
print(f"Gemini initialized: {success}")

# Test chat
if success:
    response = gemini_service.chat(
        "Xin chào, bạn có thể giải thích điểm tín dụng là gì không?",
        context={"score": 650, "category": "Fair"}
    )
    print(f"\nAI Response:\n{response}")
```

---

## 8. TÙY CHỈNH VÀ MỞ RỘNG

### 8.1. Thay đổi AI Model

```python
# Trong gemini_service.py
def initialize(self):
    # OPTION 1: Gemini 2.5 Flash (nhanh nhất, mới nhất)
    self.model = genai.GenerativeModel('gemini-2.5-flash')
    
    # OPTION 2: Gemini 2.0 Flash Experimental
    self.model = genai.GenerativeModel('gemini-2.0-flash-exp')
    
    # OPTION 3: Gemini 1.5 Pro (chính xác hơn, chậm hơn)
    self.model = genai.GenerativeModel('gemini-1.5-pro')
```

### 8.2. Customize System Prompt

**Thay đổi personality của AI:**

```python
self.system_prompt = """
[Tùy chỉnh theo nhu cầu của bạn]

Ví dụ: Thêm chuyên môn riêng
- Bạn là chuyên gia về startup funding
- Tập trung vào SME lending
- Chuyên về consumer credit
"""
```

### 8.3. Thêm Custom Functions

#### Example: Auto-generate Improvement Plan

```python
# Thêm vào gemini_service.py
def generate_30_day_plan(self, score: float, context: Dict) -> str:
    """Generate a detailed 30-day improvement roadmap"""
    
    prompt = f"""
Tạo kế hoạch cải thiện tín dụng 30 ngày chi tiết cho:
- Điểm FICO hiện tại: {int(score)}
- Mục tiêu: Tăng lên 700+

Cấu trúc:
Week 1: [Actions]
Week 2: [Actions]
Week 3: [Actions]
Week 4: [Actions]
Expected Results: [Impact]
"""
    
    response = self.model.generate_content(prompt)
    return response.text
```

#### Example: Risk Factor Deep Dive

```python
def explain_risk_factor_detail(self, factor_name: str, 
                                value: float, 
                                context: Dict) -> str:
    """Giải thích chi tiết một risk factor cụ thể"""
    
    prompt = f"""
Giải thích chi tiết về yếu tố: {factor_name}

Giá trị hiện tại: {value}
SHAP Impact: {context['shap_values'].get(factor_name, 0)}

Cung cấp:
1. Ý nghĩa của yếu tố này
2. Tại sao nó quan trọng
3. Cách cải thiện cụ thể
4. Timeline để thấy kết quả
5. Các lưu ý
"""
    
    response = self.model.generate_content(prompt)
    return response.text
```

### 8.4. Add Voice Input

```python
# Sử dụng Streamlit Audio Input
import streamlit as st
from audio_recorder_streamlit import audio_recorder

audio_bytes = audio_recorder(text="Click to speak")
if audio_bytes:
    # Convert audio to text (cần thêm speech-to-text API)
    text = convert_speech_to_text(audio_bytes)
    # Process như chat bình thường
    ai_response = gemini_service.chat(text, context)
```

### 8.5. Multi-language Support

```python
# Detect language và adjust prompt
def detect_language(message: str) -> str:
    if any(char in message for char in 'àáảãạăắằẳẵặâấầẩẫậđéèẻẽẹêếềểễệ'):
        return 'vi'
    return 'en'

def chat(self, message: str, context: Dict) -> str:
    lang = detect_language(message)
    
    if lang == 'vi':
        system_prompt = self.system_prompt_vi
    else:
        system_prompt = self.system_prompt_en
    
    # Build and send prompt
    ...
```

### 8.6. Add Feedback System

```python
# Sau mỗi AI response, thêm feedback buttons
col1, col2, col3 = st.columns([1, 1, 8])
with col1:
    if st.button("👍", key=f"like_{msg_id}"):
        log_feedback(msg_id, "positive")
with col2:
    if st.button("👎", key=f"dislike_{msg_id}"):
        log_feedback(msg_id, "negative")
```

---

## 9. BEST PRACTICES

### 9.1. Bảo mật

✅ **DO:**
- Store API key trong environment variables
- Add `.env` vào `.gitignore`
- Rotate API keys định kỳ
- Monitor API usage

❌ **DON'T:**
- Hardcode API key trong code
- Commit API key vào Git
- Share API key publicly

### 9.2. Performance

✅ **Tối ưu hóa:**
```python
# 1. Cache responses cho repeated questions
@st.cache_data(ttl=3600)
def get_cached_response(question: str, context_hash: str):
    return gemini_service.chat(question, context)

# 2. Limit message length
if len(user_input) > 500:
    st.warning("Message too long, please shorten")

# 3. Rate limiting
if len(st.session_state.chat_messages) > 50:
    st.session_state.chat_messages = st.session_state.chat_messages[-30:]
```

### 9.3. Error Handling

```python
# Robust error handling
try:
    ai_response = gemini_service.chat(message, context)
except Exception as e:
    st.error(f"AI Error: {e}")
    ai_response = generate_mock_response(message)
    st.info("Using fallback response")
```

### 9.4. User Experience

```python
# Loading indicators
with st.spinner("🤖 AI đang suy nghĩ..."):
    response = gemini_service.chat(message, context)

# Progress tracking
progress_bar = st.progress(0)
for i in range(100):
    time.sleep(0.01)
    progress_bar.progress(i + 1)
```

---

## 10. TROUBLESHOOTING

### ❌ Lỗi: "API key not found"
**Nguyên nhân:** Chưa set API key
**Giải pháp:**
```bash
# Check API key
echo %GOOGLE_API_KEY%  # Windows
echo $GOOGLE_API_KEY   # Linux/Mac

# Set lại
set GOOGLE_API_KEY=your_key
```

### ❌ Lỗi: "Rate limit exceeded"
**Nguyên nhân:** Quá nhiều requests
**Giải pháp:**
- Free tier: 15 req/min, 1500 req/day
- Implement caching
- Add delays between requests

### ❌ Lỗi: "Model not initialized"
**Nguyên nhân:** Gemini chưa được khởi tạo
**Giải pháp:**
```python
if not gemini_service._initialized:
    success = gemini_service.initialize()
    if not success:
        st.error("Failed to initialize AI")
```

### ❌ Response chậm
**Nguyên nhân:** Model quá lớn hoặc prompt dài
**Giải pháp:**
- Dùng `gemini-2.0-flash-exp` (nhanh nhất)
- Rút gọn system prompt
- Giảm context size

---

## 11. KẾT LUẬN

### Chatbot AI trong hệ thống này:

✨ **Ưu điểm:**
- Context-aware: Hiểu đầy đủ về người dùng
- Personalized: Tư vấn cá nhân hóa
- Intelligent: Sử dụng Gemini 2.5 Flash
- Integrated: Tích hợp sâu với SHAP analysis
- Bilingual: Hỗ trợ tiếng Việt

🎯 **Use Cases:**
- Giải thích điểm tín dụng
- Tư vấn cải thiện hồ sơ
- Trả lời câu hỏi tài chính
- Phân tích risk factors
- Educational content

📈 **Future Enhancements:**
- Voice input/output
- Multi-language
- Document upload & analysis
- Visual charts in chat
- Personalized learning path

---

## 12. TÀI LIỆU THAM KHẢO

- [Gemini API Documentation](https://ai.google.dev/docs)
- [Streamlit Documentation](https://docs.streamlit.io/)
- [SHAP Values Guide](https://shap.readthedocs.io/)
- [Credit Scoring Best Practices](https://www.federalreserve.gov/)

---

**Cập nhật lần cuối:** 08/01/2026
**Version:** 1.0.0
**Author:** Credit Scoring System Team
