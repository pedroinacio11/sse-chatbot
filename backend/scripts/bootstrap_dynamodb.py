from decimal import Decimal
from typing import Any, Dict, List, Optional

from app.aws import get_dynamodb_resource
from app.config import DYNAMODB_CONVERSATION_TABLE, DYNAMODB_OPERATIONAL_TABLE

CUSTOMER_ID_INDEX = "customer_id-index"

SEED_CONTRACTS = {
    "customer_id": "cliente-123",
    "total_contracts": 2,
    "active_contracts": 1,
    "contracts": [
        {
            "contract_id": "ctr-001",
            "product": "Empréstimo CLT",
            "status": "ATIVO",
            "installments": [
                {
                    "installment_number": 7,
                    "due_date": "2026-07-15",
                    "amount": Decimal("350.75"),
                    "status": "ABERTA",
                },
                {
                    "installment_number": 8,
                    "due_date": "2026-08-15",
                    "amount": Decimal("350.75"),
                    "status": "ABERTA",
                },
            ],
        },
        {
            "contract_id": "ctr-002",
            "product": "Empréstimo CLT",
            "status": "QUITADO",
            "installments": [],
        },
    ],
}


def create_table_if_not_exists(
    dynamodb,
    table_name: str,
    key_name: str,
    extra_attribute_definitions: Optional[List[Dict[str, str]]] = None,
    global_secondary_indexes: Optional[List[Dict[str, Any]]] = None,
) -> None:
    existing_tables = [table.name for table in dynamodb.tables.all()]
    if table_name in existing_tables:
        print(f"Tabela '{table_name}' já existe.")
        return

    kwargs: Dict[str, Any] = {
        "TableName": table_name,
        "KeySchema": [{"AttributeName": key_name, "KeyType": "HASH"}],
        "AttributeDefinitions": [
            {"AttributeName": key_name, "AttributeType": "S"},
            *(extra_attribute_definitions or []),
        ],
        "BillingMode": "PAY_PER_REQUEST",
    }

    if global_secondary_indexes:
        kwargs["GlobalSecondaryIndexes"] = global_secondary_indexes

    table = dynamodb.create_table(**kwargs)
    table.wait_until_exists()
    print(f"Tabela '{table_name}' criada.")


def main() -> None:
    dynamodb = get_dynamodb_resource()

    create_table_if_not_exists(
        dynamodb,
        DYNAMODB_CONVERSATION_TABLE,
        "conversation_id",
        extra_attribute_definitions=[{"AttributeName": "customer_id", "AttributeType": "S"}],
        global_secondary_indexes=[
            {
                "IndexName": CUSTOMER_ID_INDEX,
                "KeySchema": [{"AttributeName": "customer_id", "KeyType": "HASH"}],
                "Projection": {"ProjectionType": "ALL"},
            }
        ],
    )
    create_table_if_not_exists(dynamodb, DYNAMODB_OPERATIONAL_TABLE, "customer_id")

    dynamodb.Table(DYNAMODB_OPERATIONAL_TABLE).put_item(Item=SEED_CONTRACTS)
    print("Dados fake de contratos semeados para 'cliente-123'.")


if __name__ == "__main__":
    main()
