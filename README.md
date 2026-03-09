# Outlook Email Manager

一个基于Python的Outlook邮箱管理工具，使用Microsoft Graph API和AI来智能管理您的邮件。

## 功能特性

- ✅ 自动读取收件箱邮件
- ✅ AI总结邮件内容，提取关键信息
- ✅ 自动分类重要性（高/中/低）
- ✅ 标记需要回复的邮件
- ✅ 支持按日期、发件人筛选

## 前置要求

1. Python 3.11+
2. Conda (可选，但推荐)
3. Microsoft Azure账户（用于创建应用注册）
4. OpenAI API密钥（可选，用于AI总结功能）

## 安装步骤

### 1. 克隆或下载项目

```bash
cd openclaw-outlook
```

### 2. 创建并激活Conda环境

```bash
conda env create -f environment.yml
conda activate outlook-manager
```

或者使用pip安装：

```bash
pip install -r requirements.txt
```

### 3. 配置Microsoft Azure应用注册

1. 访问 [Azure Portal](https://portal.azure.com/)
2. 创建新的应用注册：
   - 名称：Outlook Email Manager
   - 支持的账户类型：任何组织目录中的账户和个人 Microsoft 账户
   - 重定向 URI：`http://localhost`
3. 复制"应用程序(客户端) ID"作为 `AZURE_CLIENT_ID`
4. 在"API权限"中添加：
   - `Mail.Read` (委托)
   - `Mail.ReadWrite` (委托)
5. 点击"授予管理员同意"

### 4. 配置环境变量

复制 `.env.example` 为 `.env` 并填写配置：

```bash
cp .env.example .env
```

编辑 `.env` 文件：

```
AZURE_CLIENT_ID=your_client_id_here
AZURE_TENANT_ID=common
AZURE_CLIENT_SECRET=

OPENAI_API_KEY=your_openai_api_key_here
OPENAI_MODEL=gpt-3.5-turbo

MAX_EMAILS=50
ENABLE_AI_SUMMARY=true
```

## 使用方法

运行应用：

```bash
python main.py
```

### 主菜单选项

1. **获取并处理新邮件** - 从收件箱获取邮件并使用AI处理
2. **查看所有邮件** - 显示已加载的邮件列表
3. **筛选邮件** - 按重要性、发件人、日期范围等筛选
4. **查看邮件详情** - 查看单封邮件的详细信息和AI总结
5. **退出** - 退出应用

## 项目结构

```
openclaw-outlook/
├── main.py                 # 主程序入口
├── src/
│   ├── __init__.py
│   ├── config.py          # 配置管理
│   ├── auth.py            # Microsoft Graph认证
│   ├── email_client.py    # 邮件客户端
│   ├── ai_processor.py    # AI处理模块
│   └── email_processor.py # 邮件处理逻辑
├── environment.yml        # Conda环境配置
├── requirements.txt       # Pip依赖
├── .env.example           # 环境变量示例
└── README.md              # 说明文档
```

## 技术栈

- **Microsoft Graph API** - 访问Outlook邮箱
- **Azure Identity** - 身份认证
- **OpenAI API** - 邮件总结和分析
- **Rich** - 命令行界面美化
- **Prompt Toolkit** - 交互式命令行

## 注意事项

- 首次运行时会通过浏览器进行Microsoft账户认证
- AI总结功能需要OpenAI API密钥
- 可以通过设置 `ENABLE_AI_SUMMARY=false` 禁用AI功能
