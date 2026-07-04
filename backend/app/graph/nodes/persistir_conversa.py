from app.graph.state import ChatState
from app.repositories.conversation_repository import ConversationRepository


repo = ConversationRepository()


def persistir_mensagem_usuario(state: ChatState) -> ChatState:
    repo.save_conversation(
        conversation_id=state["conversation_id"],
        customer_id=state.get("customer_id"),
    )
    repo.save_message(
        conversation_id=state["conversation_id"],
        message_id=state["message_id"],
        role="user",
        content=state["user_message"],
        metadata={
            "cpf_received": bool(state.get("cpf")),
        },
    )
    repo.save_checkpoint(state["conversation_id"], "persistir_mensagem_usuario", state)

    return {"status": "user_message_persisted"}


def persistir_mensagem_assistente(state: ChatState) -> ChatState:
    repo.save_message(
        conversation_id=state["conversation_id"],
        message_id=f'{state["message_id"]}-assistant',
        role="assistant",
        content=state.get("answer", ""),
        metadata={
            "model": state.get("model"),
            "input_tokens": state.get("input_tokens"),
            "output_tokens": state.get("output_tokens"),
        },
    )
    repo.save_checkpoint(state["conversation_id"], "persistir_mensagem_assistente", state)

    return {"status": "assistant_message_persisted"}
