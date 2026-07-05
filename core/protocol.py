import json
from typing import Any, Dict, Optional
from config import PROJECT_IDENTIFIER, PROTOCOL_VERSION

class Protocol:
    @staticmethod
    def encode(
        msg_type: str,
        user_id: int,
        data: Optional[Dict[str, Any]] = None,
        job_id: Optional[str] = None
    ) -> str:
        message = {
            "project": PROJECT_IDENTIFIER,
            "version": PROTOCOL_VERSION,
            "type": msg_type,
            "user_id": user_id,
        }
        
        if job_id:
            message["job_id"] = job_id
        
        if data:
            message["data"] = data
        
        return json.dumps(message, ensure_ascii=False)
    
    @staticmethod
    def decode(raw: str) -> Dict[str, Any]:
        return json.loads(raw)
    
    @staticmethod
    def is_valid(message: Dict[str, Any]) -> bool:
        return (
            message.get("project") == PROJECT_IDENTIFIER
            and message.get("version") == PROTOCOL_VERSION
            and "type" in message
            and "user_id" in message
        )
