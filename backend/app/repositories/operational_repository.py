from typing import Any, Dict


# Fake do DynamoDB operacional/domínio.
CUSTOMER_CONTRACTS = {
    "cliente-123": {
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
                        "amount": 350.75,
                        "status": "ABERTA",
                    },
                    {
                        "installment_number": 8,
                        "due_date": "2026-08-15",
                        "amount": 350.75,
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
}


class OperationalRepository:
    def find_contracts_by_customer(self, customer_id: str) -> Dict[str, Any]:
        return CUSTOMER_CONTRACTS.get(
            customer_id,
            {
                "total_contracts": 0,
                "active_contracts": 0,
                "contracts": [],
            },
        )
