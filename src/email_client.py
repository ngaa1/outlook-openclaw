from datetime import datetime, timedelta
from typing import List, Dict, Optional
from .config import Config


class EmailClient:
    def __init__(self, client, config: Config):
        self.client = client
        self.config = config
    
    def get_emails(self, max_count: Optional[int] = None, 
                   sender: Optional[str] = None,
                   start_date: Optional[datetime] = None,
                   end_date: Optional[datetime] = None) -> List[Dict]:
        if max_count is None:
            max_count = self.config.max_emails
        
        select_params = "subject,from,receivedDateTime,isRead,bodyPreview,importance"
        order_by = "receivedDateTime DESC"
        filter_parts = []
        
        if sender:
            filter_parts.append(f"contains(from/emailAddress/address, '{sender}')")
        
        if start_date:
            start_iso = start_date.isoformat() + 'Z'
            filter_parts.append(f"receivedDateTime ge {start_iso}")
        
        if end_date:
            end_iso = end_date.isoformat() + 'Z'
            filter_parts.append(f"receivedDateTime le {end_iso}")
        
        filter_str = " and ".join(filter_parts) if filter_parts else None
        
        request_url = "/me/mailFolders/Inbox/messages"
        params = {
            "$select": select_params,
            "$orderby": order_by,
            "$top": max_count
        }
        
        if filter_str:
            params["$filter"] = filter_str
        
        try:
            response = self.client.get(request_url, params=params)
            response.raise_for_status()
            data = response.json()
            
            emails = []
            for msg in data.get("value", []):
                email_data = {
                    "id": msg.get("id"),
                    "subject": msg.get("subject", ""),
                    "sender": msg.get("from", {}).get("emailAddress", {}).get("address", ""),
                    "sender_name": msg.get("from", {}).get("emailAddress", {}).get("name", ""),
                    "received_date": msg.get("receivedDateTime"),
                    "is_read": msg.get("isRead", False),
                    "body_preview": msg.get("bodyPreview", ""),
                    "importance": msg.get("importance", "normal")
                }
                emails.append(email_data)
            
            return emails
            
        except Exception as e:
            raise Exception(f"Failed to fetch emails: {str(e)}")
    
    def get_email_body(self, email_id: str) -> str:
        try:
            response = self.client.get(f"/me/messages/{email_id}?$select=body")
            response.raise_for_status()
            data = response.json()
            body = data.get("body", {}).get("content", "")
            return body
        except Exception as e:
            raise Exception(f"Failed to fetch email body: {str(e)}")
    
    def mark_as_read(self, email_id: str) -> bool:
        try:
            self.client.patch(
                f"/me/messages/{email_id}",
                json={"isRead": True}
            )
            return True
        except Exception as e:
            print(f"Failed to mark as read: {str(e)}")
            return False
