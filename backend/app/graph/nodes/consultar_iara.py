from app.graph.state import ChatState
from app.services.iara_service import IaraService


service = IaraService()


def consultar_iara(state: ChatState) -> ChatState:
    documents = service.search(state["user_message"])

    return {
        "retrieved_documents": documents,
        "status": "iara_loaded",
    }
