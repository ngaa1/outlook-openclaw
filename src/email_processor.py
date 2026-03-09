from typing import List, Dict
from datetime import datetime
from .email_client import EmailClient
from .ai_processor import AIProcessor


class EmailProcessor:
    def __init__(self, email_client: EmailClient, ai_processor: AIProcessor):
        self.email_client = email_client
        self.ai_processor = ai_processor
    
    def process_emails(self, emails: List[Dict]) -> List[Dict]:
        processed_emails = []
        
        for email in emails:
            processed_email = email.copy()
            
            ai_importance = self.ai_processor.classify_importance(
                email["subject"],
                email["body_preview"],
                email["sender"]
            )
            processed_email["ai_importance"] = ai_importance
            
            processed_email["needs_reply"] = False
            processed_email["summary"] = ""
            processed_email["key_points"] = []
            
            if ai_importance in ["high", "medium"]:
                try:
                    body = self.email_client.get_email_body(email["id"])
                    ai_result = self.ai_processor.summarize_email(email["subject"], body)
                    processed_email["summary"] = ai_result.get("summary", "")
                    processed_email["key_points"] = ai_result.get("key_points", [])
                    processed_email["needs_reply"] = ai_result.get("action_required", False)
                except Exception as e:
                    print(f"Error processing email {email['id']}: {str(e)}")
            
            processed_emails.append(processed_email)
        
        return processed_emails
    
    def filter_by_importance(self, emails: List[Dict], importance: str) -> List[Dict]:
        return [e for e in emails if e.get("ai_importance") == importance]
    
    def filter_by_date_range(self, emails: List[Dict], start_date: datetime, end_date: datetime) -> List[Dict]:
        filtered = []
        for email in emails:
            try:
                email_date = datetime.fromisoformat(email["received_date"].replace("Z", "+00:00"))
                if start_date <= email_date <= end_date:
                    filtered.append(email)
            except:
                continue
        return filtered
    
    def filter_by_sender(self, emails: List[Dict], sender: str) -> List[Dict]:
        sender_lower = sender.lower()
        return [e for e in emails if sender_lower in e["sender"].lower()]
    
    def get_urgent_emails(self, emails: List[Dict]) -> List[Dict]:
        return [e for e in emails if e.get("ai_importance") == "high" or e.get("needs_reply")]
