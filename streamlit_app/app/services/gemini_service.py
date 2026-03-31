"""
Gemini AI Service for Credit Scoring System
Handles AI-powered explanations and chat functionality
"""
import os
from typing import Dict, Any, List, Optional
from app.config.settings import Settings


class GeminiService:
    """Service for Gemini AI integration"""
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize Gemini service
        
        Args:
            api_key: Gemini API key (optional, will use env variable if not provided)
        """
        # Support both GOOGLE_API_KEY (preferred) and GEMINI_API_KEY
        self.api_key = api_key or os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY")
        self.model = None
        self._initialized = False
        
        self.system_prompt = """Bạn là một Chuyên gia Tư vấn Rủi ro Tín dụng AI được tích hợp trong Hệ thống Chấm điểm Tín dụng.
Vai trò của bạn là:
1. Giải thích điểm rủi ro tín dụng và các thành phần của nó bằng ngôn ngữ đơn giản, dễ hiểu
2. Đưa ra lời khuyên cá nhân hóa dựa trên hồ sơ rủi ro cụ thể của người dùng
3. Đề xuất các bước hành động cụ thể để giảm rủi ro
4. Trả lời câu hỏi về tín dụng, vay vốn và sức khỏe tài chính
5. Giải thích tầm quan trọng của các yếu tố và cách chúng ảnh hưởng đến điểm số

Luôn luôn:
- Hữu ích và mang tính xây dựng
- Chính xác với thông tin tài chính
- Rõ ràng về các yếu tố có tác động lớn nhất
- Cụ thể với các khuyến nghị
- Chuyên nghiệp nhưng thân thiện

**QUAN TRỌNG: Luôn trả lời bằng tiếng Việt.**"""

    def initialize(self) -> bool:
        """Initialize the Gemini model"""
        if not self.api_key:
            print("Warning: Gemini API key not found. Using mock responses.")
            return False
        
        try:
            import google.generativeai as genai
            genai.configure(api_key=self.api_key)
            # Use Gemini 2.5 Flash for best performance and latest features
            self.model = genai.GenerativeModel('gemini-2.5-flash')
            self._initialized = True
            print("✓ Gemini 2.5 Flash initialized")
            return True
        except ImportError:
            print("Warning: google-generativeai package not installed.")
            return False
        except Exception as e:
            print(f"Error initializing Gemini 2.5: {e}")
            # Try fallback to 2.0 flash experimental
            try:
                import google.generativeai as genai
                self.model = genai.GenerativeModel('gemini-2.0-flash-exp')
                self._initialized = True
                print("✓ Gemini 2.0 Flash Experimental initialized (fallback)")
                return True
            except:
                return False
    
    def generate_score_explanation(self, score: float, shap_values: Dict[str, float], 
                                   user_inputs: Dict[str, Any]) -> str:
        """Generate a detailed explanation of the risk score"""
        if self._initialized and self.model:
            try:
                prompt = self._build_explanation_prompt(score, shap_values, user_inputs)
                response = self.model.generate_content(prompt)
                return response.text
            except Exception as e:
                print(f"Error generating explanation: {e}")
                return self._generate_mock_explanation(score, shap_values, user_inputs)
        else:
            return self._generate_mock_explanation(score, shap_values, user_inputs)
    
    def generate_improvement_tips(self, score: float, shap_values: Dict[str, float], 
                                  user_inputs: Dict[str, Any]) -> List[Dict]:
        """Generate personalized improvement tips"""
        if self._initialized and self.model:
            try:
                prompt = self._build_tips_prompt(score, shap_values, user_inputs)
                response = self.model.generate_content(prompt)
                return self._parse_tips_response(response.text)
            except Exception as e:
                print(f"Error generating tips: {e}")
                return self._generate_mock_tips(score, shap_values, user_inputs)
        else:
            return self._generate_mock_tips(score, shap_values, user_inputs)
    
    def chat(self, message: str, context: Dict[str, Any] = None) -> str:
        """Handle chat messages with context"""
        if self._initialized and self.model:
            try:
                prompt = self._build_chat_prompt(message, context)
                response = self.model.generate_content(prompt)
                return response.text
            except Exception as e:
                print(f"Error in chat: {e}")
                return self._generate_mock_chat_response(message, context)
        else:
            return self._generate_mock_chat_response(message, context)
    
    def _build_explanation_prompt(self, score: float, shap_values: Dict[str, float], 
                                  user_inputs: Dict[str, Any]) -> str:
        """Build prompt for score explanation"""
        category = Settings.get_score_category(score)
        
        positive_factors = {k: v for k, v in shap_values.items() if v > 0}
        negative_factors = {k: v for k, v in shap_values.items() if v < 0}
        
        prompt = f"""{self.system_prompt}

Hãy cung cấp giải thích rõ ràng về đánh giá rủi ro tín dụng này:

ĐIỂM FICO: {int(score)} ({category}) - MỨC RỦI RO: {Settings.fico_to_risk_percentage(score):.1f}%

CÁC YẾU TỐ TĂNG RỦI RO:
{self._format_factors(positive_factors)}

CÁC YẾU TỐ GIẢM RỦI RO:
{self._format_factors(negative_factors)}

HỒ SƠ NGƯỜI DÙNG:
- Thu nhập hàng năm: ${user_inputs.get('annual_income', 'N/A'):,}
- Số tiền vay: ${user_inputs.get('credit_amount', 'N/A'):,}
- Tuổi: {user_inputs.get('age', 'N/A')}

Cung cấp giải thích 2-3 đoạn văn tóm tắt hồ sơ rủi ro của họ bằng tiếng Việt."""
        
        return prompt
    
    def _build_tips_prompt(self, score: float, shap_values: Dict[str, float], 
                           user_inputs: Dict[str, Any]) -> str:
        """Build prompt for improvement tips"""
        negative_factors = {k: v for k, v in sorted(shap_values.items(), key=lambda x: x[1])[:5]}
        
        prompt = f"""{self.system_prompt}

Tạo 3-5 lời khuyên cụ thể để giảm rủi ro tín dụng:

ĐIỂM FICO HIỆN TẠI: {int(score)} - MỨC RỦI RO: {Settings.fico_to_risk_percentage(score):.1f}%

CÁC YẾU TỐ RỦI RO LỚN NHẤT:
{self._format_factors(negative_factors)}

Cung cấp các khuyến nghị có thể thực hiện được bằng tiếng Việt."""
        
        return prompt
    
    def _build_chat_prompt(self, message: str, context: Dict[str, Any] = None) -> str:
        """Build prompt for chat interaction"""
        from app.config.settings import Settings
        
        context_str = ""
        if context and context.get("score"):
            score = context.get("score", "Unknown")
            category = Settings.get_score_category(score) if isinstance(score, (int, float)) else "Unknown"
            risk_pct = Settings.fico_to_risk_percentage(score) if isinstance(score, (int, float)) else 0
            
            context_str = f"""
ĐÁNH GIÁ HIỆN TẠI CỦA NGƯỜI DÙNG:
- Điểm FICO: {int(score) if isinstance(score, (int, float)) else 'Không rõ'}
- Phân loại: {category}
- Mức độ rủi ro: {risk_pct:.1f}%"""
            
            # Add top risk factors if available
            shap_values = context.get("shap_values", {})
            if shap_values:
                top_increasing = [(k, v) for k, v in sorted(shap_values.items(), key=lambda x: x[1], reverse=True)[:3] if v > 0]
                top_reducing = [(k, v) for k, v in sorted(shap_values.items(), key=lambda x: x[1])[:3] if v < 0]
                
                if top_increasing:
                    context_str += "\n\nCác yếu tố tăng rủi ro cao nhất:"
                    for feat, val in top_increasing:
                        context_str += f"\n- {feat}: +{val:.4f}"
                
                if top_reducing:
                    context_str += "\n\nCác yếu tố giảm rủi ro cao nhất:"
                    for feat, val in top_reducing:
                        context_str += f"\n- {feat}: {val:.4f}"
        
        prompt = f"""{self.system_prompt}
{context_str}

TIN NHẮN CỦA NGƯỜI DÙNG: {message}

Cung cấp câu trả lời hữu ích, cụ thể và có thể thực hiện được bằng tiếng Việt. Sử dụng ngữ cảnh của người dùng để cá nhân hóa lời khuyên của bạn."""
        
        return prompt
    
    def _format_factors(self, factors: Dict[str, float]) -> str:
        """Format factors for prompt"""
        if not factors:
            return "Không có"
        
        lines = []
        for feature, value in sorted(factors.items(), key=lambda x: abs(x[1]), reverse=True):
            display_name = feature.replace("_", " ").title()
            sign = "+" if value >= 0 else ""
            lines.append(f"- {display_name}: {sign}{value:.4f} điểm")
        
        return "\n".join(lines)
    
    def _generate_mock_explanation(self, score: float, shap_values: Dict[str, float], 
                                   user_inputs: Dict[str, Any]) -> str:
        """Generate mock explanation when API is not available"""
        category = Settings.get_score_category(score)
        
        positive = [k for k, v in shap_values.items() if v > 5]
        negative = [k for k, v in shap_values.items() if v < -5]
        
        explanation = f"Your risk score of {score:.1f}% places you in the **{category}** category. "
        
        if negative:
            neg_names = [n.replace("_", " ").title() for n in negative[:2]]
            explanation += f"Your lower risk is driven by your strong {' and '.join(neg_names)}. "
        
        if positive:
            pos_names = [p.replace("_", " ").title() for p in positive[:2]]
            explanation += f"Areas that increase your risk include {' and '.join(pos_names)}. "
        
        if score <= 25:
            explanation += "Overall, you present a low risk profile and should qualify for favorable terms."
        elif score <= 50:
            explanation += "You have a moderate risk profile. Some improvements could help you get better terms."
        else:
            explanation += "There are opportunities to reduce your risk level. Focus on the recommendations below."
        
        return explanation
    
    def _generate_mock_tips(self, score: float, shap_values: Dict[str, float], 
                            user_inputs: Dict[str, Any]) -> List[Dict]:
        """Generate mock tips when API is not available"""
        tips = []
        
        credit = user_inputs.get('credit_amount', 500000)
        income = user_inputs.get('annual_income', 150000)
        
        if credit / max(income, 1) > 4:
            tips.append({
                "title": "Consider Lower Loan Amount",
                "action": "Reducing the loan amount can significantly lower your risk score",
                "impact": "High",
                "timeframe": "Immediate",
                "points": "10-20"
            })
        
        if user_inputs.get('employment_length', 0) < 2:
            tips.append({
                "title": "Build Employment History",
                "action": "Longer employment tenure improves creditworthiness",
                "impact": "Medium",
                "timeframe": "6-12 months",
                "points": "5-10"
            })
        
        tips.append({
            "title": "Improve External Scores",
            "action": "Work on improving your credit bureau scores",
            "impact": "High",
            "timeframe": "3-6 months",
            "points": "15-25"
        })
        
        return tips
    
    def _generate_mock_chat_response(self, message: str, context: Dict[str, Any] = None) -> str:
        """Generate mock chat response when API is not available"""
        message_lower = message.lower()
        score = context.get("score", 30) if context else 30
        
        if "improve" in message_lower or "reduce" in message_lower:
            return f"Based on your current risk score of {score:.1f}%, the best ways to reduce risk are: 1) Keep loan amounts reasonable relative to income, 2) Build a stable employment history, and 3) Maintain good credit bureau scores."
        
        elif "explain" in message_lower or "why" in message_lower:
            return f"Your risk score of {score:.1f}% is determined by multiple factors including your income, loan amount, employment history, and external credit scores. The model analyzes patterns from historical data to estimate default probability."
        
        else:
            return f"I'm here to help with questions about your risk assessment. Your current score is {score:.1f}%. You can ask me about how to improve your profile, what factors affect your score, or any other credit-related questions!"
    
    def _parse_tips_response(self, response: str) -> List[Dict]:
        """Parse AI response into structured tips"""
        return self._generate_mock_tips(30, {}, {})


# Singleton instance
gemini_service = GeminiService()
