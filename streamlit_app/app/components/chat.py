"""
Chat Component for Credit Scoring System
"""
import streamlit as st
from typing import List, Dict
from datetime import datetime


def render_chat_section():
    """Render the AI chat assistant section"""
    
    st.markdown(
        """
        <div class="custom-card">
            <h3 style="color: #FFFFFF; font-size: 1.25rem; margin-bottom: 0.5rem;">
                💬 AI Risk Advisor
            </h3>
            <p style="color: #B0B8C4; font-size: 0.85rem;">
                Ask questions about your risk assessment and get personalized advice
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )
    
    # Initialize chat history
    if "chat_messages" not in st.session_state:
        st.session_state.chat_messages = [
            {
                "role": "assistant",
                "content": "👋 Xin chào! Tôi là Trợ lý AI Tư vấn Rủi ro được hỗ trợ bởi Gemini. Tôi có thể giúp bạn hiểu đánh giá rủi ro của mình, giải thích các yếu tố ảnh hưởng đến nó và cung cấp mẹo để cải thiện khả năng tín dụng. Tôi có thể hỗ trợ gì cho bạn hôm nay?",
                "timestamp": datetime.now().strftime("%H:%M")
            }
        ]
    
    # Chat container
    chat_container = st.container()
    
    with chat_container:
        for message in st.session_state.chat_messages:
            render_chat_message(
                message["content"],
                message["role"],
                message.get("timestamp", "")
            )
    
    # Chat input
    st.markdown("<div style='height: 1rem;'></div>", unsafe_allow_html=True)
    
    col1, col2 = st.columns([6, 1])
    
    with col1:
        user_input = st.text_input(
            "Type your message...",
            key="chat_input",
            placeholder="Ask about your risk score, tips for improvement, etc.",
            label_visibility="collapsed"
        )
    
    with col2:
        send_button = st.button("Send 📤", width='stretch')
    
    if send_button and user_input:
        st.session_state.chat_messages.append({
            "role": "user",
            "content": user_input,
            "timestamp": datetime.now().strftime("%H:%M")
        })
        
        # Use Gemini if available
        from app.services.gemini_service import gemini_service
        if not gemini_service._initialized:
            gemini_service.initialize()
        
        # Get context from session state
        context = {
            "score": st.session_state.get("risk_score", 30),
            "category": st.session_state.get("category", "Unknown"),
            "shap_values": st.session_state.get("shap_values", {}),
            "user_inputs": st.session_state.get("user_inputs", {})
        }
        
        with st.spinner("🤖 AI is thinking..."):
            if gemini_service._initialized:
                ai_response = gemini_service.chat(user_input, context)
            else:
                ai_response = generate_mock_response(user_input)
        
        st.session_state.chat_messages.append({
            "role": "assistant",
            "content": ai_response,
            "timestamp": datetime.now().strftime("%H:%M")
        })
        
        st.rerun()
    
    # Quick action buttons
    st.markdown("<div style='height: 1rem;'></div>", unsafe_allow_html=True)
    st.markdown("**Quick Questions:**")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("📉 Làm sao giảm rủi ro?", width='stretch'):
            add_quick_question("Làm thế nào để giảm điểm rủi ro của tôi?")
    
    with col2:
        if st.button("📊 Giải thích điểm của tôi", width='stretch'):
            add_quick_question("Bạn có thể giải thích các yếu tố nào đang ảnh hưởng đến điểm của tôi không?")
    
    with col3:
        if st.button("💡 Thực hành tốt nhất", width='stretch'):
            add_quick_question("Các phương pháp tốt nhất để duy trì hồ sơ rủi ro thấp là gì?")


def render_chat_message(content: str, role: str, timestamp: str = ""):
    """Render a single chat message"""
    
    if role == "user":
        st.markdown(
            f"""
            <div style="display: flex; justify-content: flex-end; margin-bottom: 1rem;">
                <div style="background: linear-gradient(135deg, #4A90D9 0%, #6BA3E0 100%); 
                            padding: 1rem 1.25rem; border-radius: 16px 16px 4px 16px; 
                            max-width: 80%; box-shadow: 0 2px 8px rgba(74, 144, 217, 0.3);">
                    <p style="color: #FFFFFF; margin: 0; font-size: 0.95rem; line-height: 1.5;">{content}</p>
                    <span style="color: rgba(255,255,255,0.6); font-size: 0.7rem; display: block; 
                                 text-align: right; margin-top: 0.5rem;">{timestamp}</span>
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )
    else:
        st.markdown(
            f"""
            <div style="display: flex; justify-content: flex-start; margin-bottom: 1rem;">
                <div style="background-color: #252B3B; border: 1px solid #3A4556; 
                            padding: 1rem 1.25rem; border-radius: 16px 16px 16px 4px; 
                            max-width: 80%;">
                    <div style="display: flex; align-items: center; margin-bottom: 0.5rem;">
                        <span style="font-size: 1.25rem; margin-right: 0.5rem;">🤖</span>
                        <span style="color: #4A90D9; font-weight: 600; font-size: 0.85rem;">AI Advisor</span>
                    </div>
                    <p style="color: #FFFFFF; margin: 0; font-size: 0.95rem; line-height: 1.6;">{content}</p>
                    <span style="color: #6B7280; font-size: 0.7rem; display: block; margin-top: 0.5rem;">{timestamp}</span>
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )


def add_quick_question(question: str):
    """Add a quick question to the chat"""
    st.session_state.chat_messages.append({
        "role": "user",
        "content": question,
        "timestamp": datetime.now().strftime("%H:%M")
    })
    
    # Use Gemini for quick questions
    from app.services.gemini_service import gemini_service
    if not gemini_service._initialized:
        gemini_service.initialize()
    
    context = {
        "score": st.session_state.get("risk_score", 30),
        "category": st.session_state.get("category", "Unknown"),
        "shap_values": st.session_state.get("shap_values", {})
    }
    
    if gemini_service._initialized:
        response = gemini_service.chat(question, context)
    else:
        response = generate_mock_response(question)
    
    st.session_state.chat_messages.append({
        "role": "assistant",
        "content": response,
        "timestamp": datetime.now().strftime("%H:%M")
    })
    
    st.rerun()


def generate_mock_response(user_input: str) -> str:
    """Generate a mock AI response"""
    
    user_input_lower = user_input.lower()
    current_score = st.session_state.get("risk_score", 30)
    
    if "reduce" in user_input_lower or "improve" in user_input_lower:
        return f"""Based on your current risk score of {current_score:.1f}%, here are recommendations to reduce your risk:

**🎯 Key Actions:**
1. **Increase Income** - Higher income relative to loan amount reduces risk
2. **Improve External Scores** - Work on your credit bureau scores
3. **Consider Lower Loan Amount** - A more conservative loan reduces default probability

**📅 Timeline:**
- Short-term: Review loan amount needs
- Medium-term: Build stable employment history
- Long-term: Improve credit bureau standings

Would you like specific advice on any of these areas?"""

    elif "explain" in user_input_lower or "factor" in user_input_lower:
        return f"""Your risk score of {current_score:.1f}% is influenced by these key factors:

**📊 Main Risk Factors:**
1. **External Credit Scores (40%)** - Your credit bureau ratings
2. **Loan to Income Ratio (25%)** - How much you're borrowing relative to income
3. **Employment Stability (15%)** - Length and stability of employment
4. **Age & Experience (10%)** - Financial maturity indicators
5. **Family & Dependents (10%)** - Financial obligations

Would you like me to explain any specific factor in more detail?"""

    elif "best practice" in user_input_lower:
        return """**🌟 Best Practices for Low Risk Profile:**

1. **Maintain Stable Employment** 📋
   - Stay with employers longer term
   - Build a consistent work history

2. **Keep Loan Amounts Reasonable** 💰
   - Don't over-borrow relative to income
   - Consider actual needs vs wants

3. **Build Credit History** 📈
   - Maintain good payment records
   - Keep credit utilization low

4. **Document Everything** 📄
   - Keep income documentation current
   - Maintain clear financial records

Would you like me to elaborate on any of these?"""

    else:
        return f"""Thanks for your question! I'm here to help with your risk assessment.

Your current score is **{current_score:.1f}%**

**I can help you with:**
- 📉 Strategies to reduce your risk score
- 📊 Understanding what affects your score
- 💳 Loan and credit advice
- 🎯 Personalized recommendations

What specific aspect would you like to explore?"""
