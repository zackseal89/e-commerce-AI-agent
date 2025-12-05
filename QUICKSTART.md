# Quick Start Guide - eCommerce Agent

## Before You Begin
You need:
1. Google API Key (Gemini) - Get from: https://aistudio.google.com/apikey
2. Google Cloud Project ID - Get from: https://console.cloud.google.com/
3. Your product data in Excel format (15 products)

## Setup Steps

### 1. Configure API Keys
```bash
cd c:\Users\user\OneDrive\Desktop\ADK\ecommerce_agent
copy .env.example .env
```
Then edit `.env` and add your actual API keys.

### 2. Add Your Product Data
Place your Excel file at:
```
c:\Users\user\OneDrive\Desktop\ADK\ecommerce_agent\data\products.xlsx
```

### 3. Run the Agent
```bash
cd c:\Users\user\OneDrive\Desktop\ADK
.venv\Scripts\activate
.venv\Scripts\adk run ecommerce_agent
```

## Test Queries
- "What products do you have?"
- "Show me cameras"
- "I like [product name], what would you recommend?"

## Web UI (Optional)
```bash
.venv\Scripts\adk web --port 8000
```
Open http://localhost:8000
