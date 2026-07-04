from app.graph.state import ChatState
from app.services.contract_service import ContractService


service = ContractService()


def consultar_contratos(state: ChatState) -> ChatState:
    contracts_summary = service.get_contracts_summary(state.get("customer_id"))

    return {
        "contracts_summary": contracts_summary,
        "status": "contracts_loaded",
    }
