from app.graph.state import ChatState


def montar_prompt(state: ChatState) -> ChatState:
    prompt = f"""
Você é um assistente de atendimento interno.

Objetivo:
Responder dúvidas sobre contratos, parcelas e regras de atendimento.

Mensagem do usuário:
{state["user_message"]}

Histórico da conversa:
{state.get("history", [])}

Resumo de contratos:
{state.get("contracts_summary", {})}

Documentos recuperados na IARA:
{state.get("retrieved_documents", [])}

Instruções:
- Seja claro e objetivo.
- Não exponha dados sensíveis completos.
- Se não tiver dados suficientes, diga quais informações faltam.
"""

    return {
        "final_prompt": prompt,
        "input_tokens": len(prompt.split()),
        "status": "prompt_built",
    }
