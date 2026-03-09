import openai
from typing import Dict, Optional
from .config import Config


class AIProcessor:
    def __init__(self, config: Config):
        self.config = config
        self.client = None
        if config.openai_api_key and config.enable_ai_summary:
            self.client = openai.OpenAI(api_key=config.openai_api_key)
    
    def summarize_email(self, subject: str, body: str) -> Dict[str, str]:
        if not self.client:
            return {
                "summary": "AI summary disabled (no API key)",
                "key_points": [],
                "action_required": False
            }
        
        try:
            prompt = f"""
Please analyze this email and provide:
1. A concise summary (2-3 sentences)
2. 3-5 key points
3. Whether action/reply is required (true/false)

Subject: {subject}
Content: {body[:4000]}

Return JSON format only:
{{
    "summary": "summary text",
    "key_points": ["point1", "point2", "point3"],
    "action_required": true/false
}}
"""
            
            response = self.client.chat.completions.create(
                model=self.config.openai_model,
                messages=[
                    {"role": "system", "content": "You are a helpful email assistant."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                max_tokens=500
            )
            
            import json
            result = json.loads(response.choices[0].message.content.strip())
            return result
            
        except Exception as e:
            print(f"AI processing error: {str(e)}")
            return {
                "summary": "Failed to generate summary",
                "key_points": [],
                "action_required": False
            }
    
    def classify_importance(self, subject: str, body: str, sender: str) -> str:
        keywords_high = ["urgent", "important", "asap", "critical", "immediate", 
                        "action required", "deadline", "emergency"]
        keywords_medium = ["meeting", "review", "discuss", "update", "question", "follow up"]
        
        subject_lower = subject.lower()
        body_lower = body.lower()
        
        for kw in keywords_high:
            if kw in subject_lower or kw in body_lower:
                return "high"
        
        for kw in keywords_medium:
            if kw in subject_lower or kw in body_lower:
                return "medium"
        
        return "low"
