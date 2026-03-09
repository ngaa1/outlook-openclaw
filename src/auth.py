from azure.identity import InteractiveBrowserCredential
from msgraph_core import GraphClientFactory, AzureIdentityAuthenticationProvider
from typing import Optional
import json
import os
from .config import Config


class OutlookAuth:
    def __init__(self, config: Config):
        self.config = config
        self.credential = None
        self.client = None
        self.token_cache_file = "token_cache.json"
    
    def authenticate(self):
        if self.client:
            return self.client
        
        try:
            print(f"\n正在使用浏览器认证...")
            print(f"客户端ID: {self.config.azure_client_id}")
            
            # 使用InteractiveBrowserCredential，配置为使用个人Microsoft账户
            self.credential = InteractiveBrowserCredential(
                client_id=self.config.azure_client_id,
                tenant_id="consumers",  # 使用consumers租户ID，适用于个人Microsoft账户
                redirect_uri="http://localhost:8400"  # 简单的本地重定向URI
            )
            
            # 先获取令牌来验证认证
            token = self.credential.get_token(self.config.scopes[0])
            print(f"\n✓ 令牌获取成功！")
            
            # 创建认证提供者
            auth_provider = AzureIdentityAuthenticationProvider(self.credential, scopes=self.config.scopes)
            
            # 创建客户端
            self.client = GraphClientFactory.create_with_default_middleware(auth_provider)
            print(f"✓ 客户端创建成功！")
            
            return self.client
            
        except Exception as e:
            print(f"详细错误信息: {str(e)}")
            raise Exception(f"Authentication failed: {str(e)}")
    
    def get_client(self):
        if not self.client:
            self.authenticate()
        return self.client
