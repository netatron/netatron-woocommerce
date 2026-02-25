"""LLM client for OpenAI API."""
import os
import json
from typing import Dict, Any, Optional
from openai import OpenAI
from app.utils.errors import LLMError
from app.utils.logging import get_logger

logger = get_logger(__name__)


class LLMClient:
    """Client for OpenAI API."""
    
    def __init__(self):
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise ValueError("OPENAI_API_KEY environment variable is required")
        
        model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
        self.client = OpenAI(api_key=api_key)
        self.model = model
    
    def interpret_nl_to_action(
        self,
        command: str,
        store_id: str,
        capabilities: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Interpret natural language command to ActionRequest JSON."""
        prompt = self._build_prompt(command, store_id, capabilities)
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a JSON translator. You convert natural language commands to structured JSON. You NEVER execute actions. You ONLY output valid JSON."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.1,
                response_format={"type": "json_object"}
            )
            
            content = response.choices[0].message.content
            if not content:
                raise LLMError("Empty response from LLM")
            
            # Parse JSON
            try:
                action_request = json.loads(content)
                return action_request
            except json.JSONDecodeError as e:
                logger.error(f"Invalid JSON from LLM: {content}")
                raise LLMError(f"LLM returned invalid JSON: {str(e)}")
            
        except Exception as e:
            if isinstance(e, LLMError):
                raise
            logger.error(f"Error calling LLM: {e}")
            raise LLMError(f"Failed to call LLM: {str(e)}")
    
    def _build_prompt(
        self,
        command: str,
        store_id: str,
        capabilities: Dict[str, Any]
    ) -> str:
        """Build prompt for LLM."""
        available_actions = []
        if capabilities.get("can_list_products"):
            available_actions.append("list_products")
        if capabilities.get("can_create_product"):
            available_actions.append("create_product")
        if capabilities.get("can_delete_product"):
            available_actions.append("delete_product")
        
        action_schema = {
            "action": "string (one of: " + ", ".join(available_actions) + ")",
            "store_id": "string (UUID)",
            "filters": {
                "search": "string (optional)",
                "category": "string (optional)",
                "status": "string (optional)",
                "per_page": "integer (optional, 1-100)",
                "page": "integer (optional, >=1)"
            },
            "product": {
                "name": "string (required)",
                "description": "string (optional)",
                "price": "number (optional)",
                "categories": "array of strings (optional, default: empty array [])",
                "tags": "array of strings (optional, default: empty array [])",
                "status": "string (optional, default: 'draft')"
            },
            "product_id": "string (required for delete_product)",
            "force": "boolean (optional, default: false)"
        }
        
        prompt = f"""Convert the following natural language command to a structured ActionRequest JSON.

Available actions: {', '.join(available_actions) if available_actions else 'NONE'}

ActionRequest JSON Schema:
{json.dumps(action_schema, indent=2)}

Store capabilities:
- can_list_products: {capabilities.get('can_list_products', False)}
- can_create_product: {capabilities.get('can_create_product', False)}
- can_delete_product: {capabilities.get('can_delete_product', False)}

Command: "{command}"

Store ID: {store_id}

IMPORTANT:
- Output ONLY valid JSON matching the ActionRequest schema
- Do NOT add any comments or explanations
- Do NOT execute any actions
- If the command is ambiguous or cannot be mapped to an action, set action to the closest match and include error details
- For create_product, include all product fields mentioned in the command
- IMPORTANT: Always include 'type' field in product object set to 'simple' (this is required by WooCommerce)
- Always use empty arrays [] for categories and tags if not specified, never use null
- Example product object: {{"name": "Product Name", "type": "simple", "price": 100, "categories": [], "tags": []}}
- For list_products, extract any filters (search, category, status) from the command

Output the JSON now:"""
        
        return prompt
