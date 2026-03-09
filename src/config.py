import os
from dotenv import load_dotenv


class Config:
    def __init__(self):
        load_dotenv()
        
        self.azure_client_id = os.getenv("AZURE_CLIENT_ID")
        self.azure_tenant_id = os.getenv("AZURE_TENANT_ID", "common")
        self.azure_client_secret = os.getenv("AZURE_CLIENT_SECRET")
        
        self.openai_api_key = os.getenv("OPENAI_API_KEY")
        self.openai_model = os.getenv("OPENAI_MODEL", "gpt-3.5-turbo")
        
        self.max_emails = int(os.getenv("MAX_EMAILS", "50"))
        self.enable_ai_summary = os.getenv("ENABLE_AI_SUMMARY", "true").lower() == "true"
        
        self.scopes = ["Mail.Read", "Mail.ReadWrite"]
