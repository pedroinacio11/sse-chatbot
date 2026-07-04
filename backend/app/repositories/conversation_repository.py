from typing import Any, Dict, List, Optional

from boto3.dynamodb.conditions import Key

from app.aws import get_dynamodb_resource
from app.config import DYNAMODB_CONVERSATION_TABLE

CUSTOMER_ID_INDEX = "customer_id-index"


class ConversationRepository:
    def __init__(self):
        self.table = get_dynamodb_resource().Table(DYNAMODB_CONVERSATION_TABLE)

    def create_conversation(
        self,
        conversation_id: str,
        agent_id: str,
        customer_id: Optional[str] = None,
    ) -> None:
        item = {
            "conversation_id": conversation_id,
            "agent_id": agent_id,
            "status": "created",
        }
        if customer_id:
            item["customer_id"] = customer_id

        self.table.put_item(
            Item=item,
            ConditionExpression="attribute_not_exists(conversation_id)",
        )

    def get_conversation_owner(self, conversation_id: str) -> Optional[str]:
        response = self.table.get_item(
            Key={"conversation_id": conversation_id},
            ProjectionExpression="agent_id",
        )
        return response.get("Item", {}).get("agent_id")

    def list_conversations_by_customer(self, customer_id: Optional[str]) -> List[Dict[str, Any]]:
        if not customer_id:
            return []

        response = self.table.query(
            IndexName=CUSTOMER_ID_INDEX,
            KeyConditionExpression=Key("customer_id").eq(customer_id),
        )
        return response.get("Items", [])

    def get_history(self, conversation_id: str) -> List[Dict[str, Any]]:
        response = self.table.get_item(Key={"conversation_id": conversation_id})
        return response.get("Item", {}).get("messages", [])

    def save_conversation(self, conversation_id: str, customer_id: Optional[str] = None) -> None:
        update_expression = "SET #status = if_not_exists(#status, :status)"
        expression_values: Dict[str, Any] = {":status": "created"}

        if customer_id:
            update_expression += ", customer_id = :customer_id"
            expression_values[":customer_id"] = customer_id

        self.table.update_item(
            Key={"conversation_id": conversation_id},
            UpdateExpression=update_expression,
            ExpressionAttributeNames={"#status": "status"},
            ExpressionAttributeValues=expression_values,
        )

    def save_message(
        self,
        conversation_id: str,
        message_id: str,
        role: str,
        content: str,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> None:
        message = {
            "message_id": message_id,
            "role": role,
            "content": content,
            "metadata": metadata or {},
        }

        self.table.update_item(
            Key={"conversation_id": conversation_id},
            UpdateExpression=(
                "SET messages = list_append(if_not_exists(messages, :empty_list), :message)"
            ),
            ExpressionAttributeValues={
                ":message": [message],
                ":empty_list": [],
            },
        )

    def save_checkpoint(self, conversation_id: str, node: str, state: Dict[str, Any]) -> None:
        checkpoint = {
            "node": node,
            "state_snapshot": {
                "conversation_id": state.get("conversation_id"),
                "message_id": state.get("message_id"),
                "customer_id": state.get("customer_id"),
                "status": state.get("status"),
            },
        }

        self.table.update_item(
            Key={"conversation_id": conversation_id},
            UpdateExpression="SET last_checkpoint = :checkpoint",
            ExpressionAttributeValues={":checkpoint": checkpoint},
        )
