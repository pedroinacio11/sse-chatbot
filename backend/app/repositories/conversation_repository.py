from typing import Any, Dict, List


# Fake do DynamoDB de conversa/estado.
CONVERSATIONS: Dict[str, Dict[str, Any]] = {}
MESSAGES: Dict[str, List[Dict[str, Any]]] = {}


class ConversationRepository:
    def get_history(self, conversation_id: str) -> List[Dict[str, Any]]:
        return MESSAGES.get(conversation_id, [])

    def save_conversation(self, conversation_id: str, customer_id: str | None = None) -> None:
        if conversation_id not in CONVERSATIONS:
            CONVERSATIONS[conversation_id] = {
                "conversation_id": conversation_id,
                "customer_id": customer_id,
                "status": "created",
            }

        if customer_id:
            CONVERSATIONS[conversation_id]["customer_id"] = customer_id

    def save_message(
        self,
        conversation_id: str,
        message_id: str,
        role: str,
        content: str,
        metadata: Dict[str, Any] | None = None,
    ) -> None:
        MESSAGES.setdefault(conversation_id, [])
        MESSAGES[conversation_id].append(
            {
                "message_id": message_id,
                "role": role,
                "content": content,
                "metadata": metadata or {},
            }
        )

    def save_checkpoint(self, conversation_id: str, node: str, state: Dict[str, Any]) -> None:
        CONVERSATIONS.setdefault(conversation_id, {"conversation_id": conversation_id})
        CONVERSATIONS[conversation_id]["last_checkpoint"] = {
            "node": node,
            "state_snapshot": {
                "conversation_id": state.get("conversation_id"),
                "message_id": state.get("message_id"),
                "customer_id": state.get("customer_id"),
                "status": state.get("status"),
            },
        }
