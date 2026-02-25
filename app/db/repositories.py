"""Database repositories."""
from sqlalchemy.orm import Session
from sqlalchemy import text
from typing import Optional
import uuid
import json
from datetime import datetime
from app.models.store import StoreProfile, StoreCapabilities
from app.security.encryption import encrypt_value, decrypt_value


class StoreRepository:
    """Repository for store operations."""
    
    @staticmethod
    def create_store(
        db: Session,
        base_url: str,
        consumer_key: str,
        consumer_secret: str,
        store_profile: StoreProfile,
        capabilities: StoreCapabilities
    ) -> str:
        """Create a new store record."""
        store_id = str(uuid.uuid4())
        
        db.execute(
            text("""
                INSERT INTO stores (id, base_url, consumer_key_encrypted, consumer_secret_encrypted,
                                  store_profile, capabilities, discovered_at)
                VALUES (:id, :base_url, :consumer_key, :consumer_secret,
                       :store_profile, :capabilities, :discovered_at)
            """),
            {
                "id": store_id,
                "base_url": base_url,
                "consumer_key": encrypt_value(consumer_key),
                "consumer_secret": encrypt_value(consumer_secret),
                "store_profile": json.dumps(store_profile.model_dump(mode='json')),
                "capabilities": json.dumps(capabilities.model_dump(mode='json')),
                "discovered_at": datetime.utcnow()
            }
        )
        db.commit()  # Explicit commit
        
        return store_id
    
    @staticmethod
    def get_store(db: Session, store_id: str) -> Optional[dict]:
        """Get store by ID."""
        result = db.execute(
            text("""
                SELECT id, base_url, consumer_key_encrypted, consumer_secret_encrypted,
                       store_profile, capabilities, discovered_at
                FROM stores
                WHERE id = :store_id
            """),
            {"store_id": store_id}
        ).fetchone()
        
        if not result:
            return None
        
        return {
            "id": result[0],
            "base_url": result[1],
            "consumer_key": decrypt_value(result[2]),
            "consumer_secret": decrypt_value(result[3]),
            "store_profile": StoreProfile.model_validate(json.loads(result[4]) if isinstance(result[4], str) else result[4]),
            "capabilities": StoreCapabilities.model_validate(json.loads(result[5]) if isinstance(result[5], str) else result[5]),
            "discovered_at": result[6]
        }
    
    @staticmethod
    def get_store_credentials(db: Session, store_id: str) -> Optional[tuple[str, str]]:
        """Get store credentials."""
        result = db.execute(
            text("""
                SELECT consumer_key_encrypted, consumer_secret_encrypted
                FROM stores
                WHERE id = :store_id
            """),
            {"store_id": store_id}
        ).fetchone()
        
        if not result:
            return None
        
        return (decrypt_value(result[0]), decrypt_value(result[1]))


class AuditLogRepository:
    """Repository for audit log operations."""
    
    @staticmethod
    def create_log(
        db: Session,
        store_id: str,
        action_type: str,
        action_request: dict,
        action_response: Optional[dict],
        status: str,
        error_message: Optional[str] = None,
        execution_time_ms: Optional[int] = None
    ) -> str:
        """Create audit log entry."""
        log_id = str(uuid.uuid4())
        
        db.execute(
            text("""
                INSERT INTO audit_logs (id, store_id, action_type, action_request, action_response,
                                       executed_at, status, error_message, execution_time_ms)
                VALUES (:id, :store_id, :action_type, :action_request, :action_response,
                       :executed_at, :status, :error_message, :execution_time_ms)
            """),
            {
                "id": log_id,
                "store_id": store_id,
                "action_type": action_type,
                "action_request": json.dumps(action_request),
                "action_response": json.dumps(action_response) if action_response else None,
                "executed_at": datetime.utcnow(),
                "status": status,
                "error_message": error_message,
                "execution_time_ms": execution_time_ms
            }
        )
        
        return log_id
