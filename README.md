# eCommerce Product Assistant Agent

An enthusiastic AI agent built with Google ADK that helps customers discover products and provides personalized recommendations.

## Features
- 🔍 **Product Search**: Search products by name, description, or category
- 💡 **Smart Recommendations**: Get personalized product recommendations
- 🎯 **Enthusiastic Persona**: Warm, friendly, and genuinely helpful
- 📊 **Excel Integration**: Reads product data from Excel files

## Setup

### 1. Configure Environment Variables
Create or edit the `.env` file in this directory:
```bash
GOOGLE_API_KEY=your_gemini_api_key_here
GOOGLE_CLOUD_PROJECT=your_project_id_here
```

### 2. Add Your Product Data
Place your product Excel file at `data/products.xlsx`. 

**Required format**: The Excel file should have headers in the first row. Common column names include:
- `product_id` or `id`
- `name` or `product_name`
- `description`
- `price`
- `category` or `type`

The agent is flexible and will work with different column names!

### 3. Install Dependencies
From the parent directory (ADK), activate the virtual environment and ensure dependencies are installed:
```bash
.venv\Scripts\activate
pip install -r ecommerce_agent/requirements.txt
```

## Running the Agent

### CLI Mode (Terminal Chat)
```bash
.venv\Scripts\adk run ecommerce_agent
```

### Web UI Mode (Browser Chat)
```bash
.venv\Scripts\adk web --port 8000
```
Then open `http://localhost:8000` in your browser.

## Example Interactions

**Customer**: "What cameras do you have?"
**Agent**: Uses `search_products` to find all cameras in the catalog.

**Customer**: "I like the Sony A7 III, what else would you recommend?"
**Agent**: Uses `get_recommendations` to suggest similar products.

**Customer**: "Tell me about the Canon EOS R5"
**Agent**: Uses `search_products` to find and describe the product details.

## Project Structure
```
ecommerce_agent/
├── agent.py              # Main agent configuration
├── tools.py              # Custom search & recommendation tools
├── product_loader.py     # Excel data loader with caching
├── .env                  # API keys (not committed)
├── requirements.txt      # Python dependencies
├── data/
│   └── products.xlsx     # Product catalog (add your own)
└── README.md            # This file
```

## Customization

### Adjust the Persona
Edit the `instruction` field in `agent.py` to change the agent's personality.

### Add More Tools
Define new functions in `tools.py` and add them to the `tools` list in `agent.py`.

### Change the Model
Update the `model` parameter in `agent.py` to use different Gemini models.

## Notes
- The agent caches product data in memory after the first load for better performance
- Excel files are read using `openpyxl`, which supports `.xlsx` format
- The search is case-insensitive and matches across all product fields
