from decimal import Decimal
from typing import Any, Dict

from app.aws import get_dynamodb_resource
from app.config import DYNAMODB_OPERATIONAL_TABLE


def _from_dynamo(value: Any) -> Any:
    if isinstance(value, Decimal):
        return int(value) if value % 1 == 0 else float(value)
    if isinstance(value, list):
        return [_from_dynamo(item) for item in value]
    if isinstance(value, dict):
        return {key: _from_dynamo(item) for key, item in value.items()}
    return value


class OperationalRepository:
    def __init__(self):
        self.table = get_dynamodb_resource().Table(DYNAMODB_OPERATIONAL_TABLE)

    def find_contracts_by_customer(self, customer_id: str) -> Dict[str, Any]:
        response = self.table.get_item(Key={"customer_id": customer_id})
        item = response.get("Item")

        if not item:
            return {
                "total_contracts": 0,
                "active_contracts": 0,
                "contracts": [],
            }

        return _from_dynamo(item)
