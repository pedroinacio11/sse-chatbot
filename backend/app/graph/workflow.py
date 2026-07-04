from typing import Any, AsyncIterator, Dict

from langgraph.graph import END, START, StateGraph

from app.graph.state import ChatState
from app.graph.nodes.carregar_conversa import carregar_conversa
from app.graph.nodes.resolver_cliente import resolver_cliente
from app.graph.nodes.consultar_contratos import consultar_contratos
from app.graph.nodes.consultar_iara import consultar_iara
from app.graph.nodes.montar_prompt import montar_prompt
from app.graph.nodes.persistir_conversa import (
    persistir_mensagem_assistente,
    persistir_mensagem_usuario,
)
from app.services.bedrock_service import BedrockService


def build_graph():
    builder = StateGraph(ChatState)

    builder.add_node("carregar_conversa", carregar_conversa)
    builder.add_node("resolver_cliente", resolver_cliente)
    builder.add_node("consultar_contratos", consultar_contratos)
    builder.add_node("consultar_iara", consultar_iara)
    builder.add_node("montar_prompt", montar_prompt)
    builder.add_node("persistir_mensagem_usuario", persistir_mensagem_usuario)

    builder.add_edge(START, "carregar_conversa")
    builder.add_edge("carregar_conversa", "resolver_cliente")
    builder.add_edge("resolver_cliente", "consultar_contratos")
    builder.add_edge("consultar_contratos", "consultar_iara")
    builder.add_edge("consultar_iara", "montar_prompt")
    builder.add_edge("montar_prompt", "persistir_mensagem_usuario")
    builder.add_edge("persistir_mensagem_usuario", END)

    return builder.compile()


graph = build_graph()
bedrock_service = BedrockService()


async def run_chat_workflow_stream(
    conversation_id: str,
    message_id: str,
    cpf: str | None,
    user_message: str,
) -> AsyncIterator[Dict[str, Any]]:
    initial_state: ChatState = {
        "conversation_id": conversation_id,
        "message_id": message_id,
        "cpf": cpf,
        "user_message": user_message,
    }

    yield {"type": "status", "status": "Executando workflow LangGraph"}

    state = await graph.ainvoke(initial_state)

    yield {"type": "status", "status": "Chamando Bedrock fake com streaming"}

    full_answer = ""

    async for token in bedrock_service.stream_answer(state["final_prompt"]):
        full_answer += token
        yield {
            "type": "token",
            "content": token,
        }

    final_state: ChatState = {
        **state,
        "answer": full_answer,
        "model": "fake-bedrock-claude",
        "output_tokens": len(full_answer.split()),
        "status": "answered",
    }

    persistir_mensagem_assistente(final_state)

    yield {
        "type": "done",
        "data": {
            "conversation_id": conversation_id,
            "message_id": message_id,
            "status": "completed",
            "model": final_state["model"],
            "input_tokens": final_state.get("input_tokens", 0),
            "output_tokens": final_state.get("output_tokens", 0),
        },
    }
