from typing import Any, Dict

from app.repositories.operational_repository import OperationalRepository


class ContractService:
    def __init__(self):
        self.repository = OperationalRepository()

    def get_contracts_summary(self, customer_id: str | None) -> Dict[str, Any]:
        if not customer_id:
            return {
                "total_contracts": 0,
                "active_contracts": 0,
                "contracts": [],
            }

        data = self.repository.find_contracts_by_customer(customer_id)

        active_contracts = [
            c for c in data.get("contracts", [])
            if c.get("status") == "ATIVO"
        ]

        next_installment = None
        if active_contracts and active_contracts[0].get("installments"):
            next_installment = active_contracts[0]["installments"][0]

        return {
            "total_contracts": data.get("total_contracts", 0),
            "active_contracts": data.get("active_contracts", 0),
            "next_installment": next_installment,
            "active_contract_ids": [c["contract_id"] for c in active_contracts],
        }
