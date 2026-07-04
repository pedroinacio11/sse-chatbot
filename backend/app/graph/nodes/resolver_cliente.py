from app.graph.state import ChatState
from app.services.customer_service import CustomerService


service = CustomerService()


def resolver_cliente(state: ChatState) -> ChatState:
    customer_id = service.resolve_customer_id_by_cpf(state.get("cpf"))

    if not customer_id:
        return {
            "customer_id": None,
            "status": "customer_not_resolved",
        }

    return {
        "customer_id": customer_id,
        "status": "customer_resolved",
    }
