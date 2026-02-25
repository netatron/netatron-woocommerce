"""Parser for LLM responses."""
import json
from typing import Dict, Any
from app.models.action import ActionRequest
from app.utils.errors import LLMError, ValidationError
from app.utils.logging import get_logger

logger = get_logger(__name__)


class LLMParser:
    """Parses LLM responses to ActionRequest."""
    
    @staticmethod
    def parse_action_request(
        llm_response: Dict[str, Any],
        store_id: str
    ) -> ActionRequest:
        """Parse LLM response to ActionRequest."""
        try:
            # Ensure store_id is set
            llm_response["store_id"] = store_id
            llm_response["source"] = "nl"
            
            # Validate and create ActionRequest
            try:
                action_request = ActionRequest.model_validate(llm_response)
                return action_request
            except Exception as e:
                logger.error(f"Failed to validate ActionRequest: {e}")
                raise ValidationError(f"Invalid ActionRequest from LLM: {str(e)}")
            
        except Exception as e:
            if isinstance(e, (LLMError, ValidationError)):
                raise
            logger.error(f"Error parsing LLM response: {e}")
            raise LLMError(f"Failed to parse LLM response: {str(e)}")
