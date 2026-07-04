from app.graph.state import ChatState
from app.repositories.conversation_repository import ConversationRepository


repo = ConversationRepository()


def carregar_conversa(state: ChatState) -> ChatState:
    history = repo.get_history(state["conversation_id"])
    repo.save_checkpoint(state["conversation_id"], "carregar_conversa", state)

    return {
        "history": history,
        "status": "conversation_loaded",
    }
