import json
import requests
import streamlit as st


BASE_URL = "http://localhost:8000"
CONVERSATIONS_URL = f"{BASE_URL}/conversations"
CHAT_URL = f"{BASE_URL}/chat/stream"

st.set_page_config(
    page_title="Chat LangGraph SSE MVP",
    page_icon="🤖",
    layout="centered",
)

st.title("🤖 Chat LangGraph + SSE")
st.caption("Frontend Streamlit consumindo SSE do backend FastAPI")

if "messages" not in st.session_state:
    st.session_state.messages = []

if "conversation_id" not in st.session_state:
    st.session_state.conversation_id = None


def create_conversation(agent_id: str, cpf: str) -> None:
    response = requests.post(
        CONVERSATIONS_URL,
        json={"cpf": cpf},
        headers={"X-Agent-Id": agent_id},
        timeout=30,
    )
    response.raise_for_status()
    st.session_state.conversation_id = response.json()["conversation_id"]
    st.session_state.messages = []


with st.sidebar:
    st.subheader("Atendente (fake auth)")
    agent_id = st.text_input("ID do atendente", value="atendente-1")
    cpf = st.text_input("CPF do cliente", value="12345678900")

    if st.button("Nova conversa"):
        create_conversation(agent_id, cpf)

    if st.session_state.conversation_id:
        st.caption(f"conversation_id: {st.session_state.conversation_id}")

    st.markdown("---")
    st.caption("Conversas anteriores desse CPF (visão cross-atendente)")

    try:
        historico_response = requests.get(
            CONVERSATIONS_URL,
            params={"cpf": cpf},
            headers={"X-Agent-Id": agent_id},
            timeout=30,
        )
        historico_response.raise_for_status()
        for conversa in historico_response.json():
            st.caption(
                f"{conversa['conversation_id']} — atendente {conversa['agent_id']} "
                f"({conversa.get('status')})"
            )
    except requests.RequestException as exc:
        st.caption(f"Não foi possível carregar o histórico: {exc}")

    st.markdown("---")
    st.caption(
        "Streamlit não usa EventSource nativo, mas consome o SSE com requests stream=True."
    )


if st.session_state.conversation_id is None:
    create_conversation(agent_id, cpf)


for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])


prompt = st.chat_input("Digite sua pergunta")

if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})

    with st.chat_message("user"):
        st.markdown(prompt)

    payload = {
        "conversation_id": st.session_state.conversation_id,
        "cpf": cpf,
        "message": prompt,
    }

    with st.chat_message("assistant"):
        placeholder = st.empty()
        status_placeholder = st.empty()
        answer = ""
        current_event = None

        try:
            response = requests.post(
                CHAT_URL,
                json=payload,
                headers={"X-Agent-Id": agent_id},
                stream=True,
                timeout=120,
            )
            response.raise_for_status()

            for raw_line in response.iter_lines(decode_unicode=True):
                if not raw_line:
                    continue

                if raw_line.startswith("event:"):
                    current_event = raw_line.replace("event:", "").strip()
                    continue

                if raw_line.startswith("data:"):
                    data = raw_line.replace("data:", "").strip()
                    event_payload = json.loads(data)

                    if current_event == "metadata":
                        status_placeholder.caption(
                            f"conversation_id: {event_payload.get('conversation_id')} | "
                            f"message_id: {event_payload.get('message_id')}"
                        )

                    elif current_event == "status":
                        status_placeholder.caption(event_payload.get("status"))

                    elif current_event == "token":
                        answer += event_payload.get("content", "")
                        placeholder.markdown(answer + "▌")

                    elif current_event == "done":
                        placeholder.markdown(answer)
                        status_placeholder.caption(
                            f"Concluído | modelo={event_payload.get('model')} | "
                            f"input_tokens={event_payload.get('input_tokens')} | "
                            f"output_tokens={event_payload.get('output_tokens')}"
                        )

                    elif current_event == "error":
                        st.error(event_payload.get("message"))
                        st.code(event_payload.get("detail"))

            st.session_state.messages.append(
                {
                    "role": "assistant",
                    "content": answer,
                }
            )

        except requests.HTTPError as exc:
            st.error(f"Erro ao chamar o backend ({exc.response.status_code}).")
            st.code(exc.response.text)

        except requests.RequestException as exc:
            st.error("Erro ao chamar o backend.")
            st.code(str(exc))
