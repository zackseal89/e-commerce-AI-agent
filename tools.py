"""Custom tools for the eCommerce agent.

Provides product search and recommendation capabilities using Supabase.
"""
import os
from typing import List, Dict, Any
from supabase import create_client, Client

# Initialize Supabase client
# Note: In a real app, you might want to initialize this lazily or in a separate module
def get_supabase() -> Client:
    url = os.environ.get("SUPABASE_URL")
    key = os.environ.get("SUPABASE_KEY")
    if not url or not key:
        raise ValueError("SUPABASE_URL and SUPABASE_KEY must be set in environment variables")
    return create_client(url, key)


def search_products(query: str) -> str:
    """Search for products by name, description, or category.
    
    Use this tool when a customer asks about specific products, 
    wants to browse categories, or asks "what do you have?".
    
    Args:
        query: Search query (e.g., "camera", "laptop", "electronics")
    
    Returns:
        JSON string containing matching products with their details
    """
    try:
        supabase = get_supabase()
        
        # Synonym mapping for better search results
        synonyms = {
            'headphones': ['earbuds', 'headset'],
            'audio': ['speaker', 'earbuds', 'headphones', 'sound'],
            'audio equipment': ['speaker', 'earbuds', 'headphones'],
            'speaker': ['bluetooth speaker', 'audio'],
            'water': ['bottle', 'hydration'],
            'lamp': ['light', 'lighting'],
            'fitness': ['tracker', 'health', 'wearable'],
            'home': ['diffuser', 'lamp', 'aroma'],
            'kitchen': ['blender'],
            'office': ['stand', 'laptop stand'],
            'smart': ['plug', 'smart home', 'automation'],
        }
        
        # 1. Preprocessing
        # Replace hyphens and underscores with spaces to handle "LAPTOP-001" vs "Laptop 001"
        clean_query = query.replace('-', ' ').replace('_', ' ')
        query_lower = clean_query.lower()
        
        # Split into tokens
        tokens = query_lower.split()
        
        # Build search terms (synonyms)
        search_terms = [query_lower]
        for key, values in synonyms.items():
            if key in query_lower:
                search_terms.extend(values)
        
        results = []
        seen_ids = set()

        def add_results(new_results):
            for p in new_results:
                if p['id'] not in seen_ids:
                    results.append(p)
                    seen_ids.add(p['id'])

        # Strategy 1: Exact/Phrase Match (Original Logic but with clean query)
        # We try both original query and clean query
        queries_to_try = [query, clean_query]
        for q in queries_to_try:
            response = supabase.table('products').select("*").or_(
                f"name.ilike.%{q}%,description.ilike.%{q}%,category.ilike.%{q}%"
            ).execute()
            add_results(response.data)
        
        # Strategy 2: Token-based AND (All tokens must be present)
        # Only if we have multiple tokens and haven't found much
        if len(tokens) > 1 and len(results) < 5:
            # Construct a filter where name OR description contains token1 AND name OR description contains token2...
            # This is hard to do with a single Supabase query builder call for "OR columns AND AND tokens".
            # Instead, we can try a simpler approach: Search for the first token, then filter in Python, 
            # OR (better) use Supabase's text search if enabled, but we stick to ilike for compatibility.
            
            # Let's try finding products that match ANY token, then rank/filter in Python for AND.
            or_filter = ",".join([f"name.ilike.%{t}%,description.ilike.%{t}%" for t in tokens])
            response = supabase.table('products').select("*").or_(or_filter).execute()
            
            # Filter for AND logic in Python
            candidates = response.data
            for p in candidates:
                p_text = (p.get('name', '') + ' ' + p.get('description', '') + ' ' + p.get('category', '')).lower()
                if all(t in p_text for t in tokens):
                    add_results([p])

        # Strategy 3: Token-based OR (Any token matches) - Fallback
        if not results and len(tokens) > 1:
             or_filter = ",".join([f"name.ilike.%{t}%,description.ilike.%{t}%" for t in tokens])
             response = supabase.table('products').select("*").or_(or_filter).execute()
             add_results(response.data)

        # Strategy 4: Synonyms (Existing logic)
        if not results and len(search_terms) > 1:
            for term in search_terms[1:]:
                response = supabase.table('products').select("*").or_(
                    f"name.ilike.%{term}%,description.ilike.%{term}%,category.ilike.%{term}%"
                ).execute()
                add_results(response.data)
                if len(results) >= 5: 
                    break
        
        if not results:
            return f"I couldn't find any products matching '{query}'. Try a different search term!"
        
        # Format results
        response_text = f"Found {len(results)} product(s) matching '{query}':\n\n"
        for i, product in enumerate(results[:10], 1): # Limit to top 10
            response_text += f"{i}. {_format_product(product)}\n"
        
        return response_text

    except Exception as e:
        return f"Error searching for products: {str(e)}"


def get_recommendations(product_name: str, limit: int = 3) -> str:
    """Get product recommendations based on a given product.
    
    Use this tool when a customer expresses interest in a product
    and asks "what else would you recommend?" or "similar products".
    
    Args:
        product_name: The name of the product the customer is interested in
        limit: Maximum number of recommendations to return (default: 3)
    
    Returns:
        JSON string containing recommended products
    """
    try:
        supabase = get_supabase()
        
        # First, find the source product to get its category
        response = supabase.table('products').select("*").ilike('name', f"%{product_name}%").limit(1).execute()
        
        if not response.data:
            return f"I couldn't find the product '{product_name}'. Please provide a valid product name."
        
        source_product = response.data[0]
        category = source_product.get('category')
        
        if not category:
             # Fallback: just return random products if no category
             rec_response = supabase.table('products').select("*").neq('id', source_product['id']).limit(limit).execute()
        else:
            # Recommend products from the same category
            rec_response = supabase.table('products').select("*")\
                .eq('category', category)\
                .neq('id', source_product['id'])\
                .limit(limit)\
                .execute()
        
        recommendations = rec_response.data
        
        if not recommendations:
            return f"I don't have similar recommendations for {product_name} at the moment."
        
        # Format response
        response_text = f"Based on your interest in {product_name}, I recommend:\n\n"
        for i, product in enumerate(recommendations, 1):
            response_text += f"{i}. {_format_product(product)}\n"
        
        return response_text

    except Exception as e:
        return f"Error getting recommendations: {str(e)}"


def _format_product(product: Dict[str, Any]) -> str:
    """Format a product dictionary as a readable string.
    
    Args:
        product: Product dictionary
    
    Returns:
        Formatted string representation
    """
    name = product.get('name', 'Unknown Product')
    price = product.get('price')
    desc = product.get('description')
    
    # Build formatted string
    result = f"**{name}**"
    if price:
        result += f" - ${price}"
    if desc:
        # Truncate description if too long
        if len(desc) > 100:
            desc = desc[:97] + "..."
        result += f"\n   {desc}"
    
    return result
