import json
import requests
import streamlit as st


BACKEND_URL = "http://localhost:8000/chat/stream"

st.set_page_config(
    page_title="Chat LangGraph SSE MVP",
    page_icon="🤖",
    layout="centered",
)

st.title("🤖 Chat LangGraph + SSE")
st.caption("Frontend Streamlit consumindo SSE do backend FastAPI")

if "conversation_id" not in st.session_state:
    st.session_state.conversation_id = "conv-demo-001"

if "messages" not in st.session_state:
    st.session_state.messages = []


with st.sidebar:
    st.subheader("Configuração")
    st.session_state.conversation_id = st.text_input(
        "Conversation ID",
        value=st.session_state.conversation_id,
    )
    cpf = st.text_input("CPF fake", value="12345678900")

    st.markdown("---")
    st.caption(
        "Streamlit não usa EventSource nativo, mas consome o SSE com requests stream=True."
    )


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
                BACKEND_URL,
                json=payload,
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

        except requests.RequestException as exc:
            st.error("Erro ao chamar o backend.")
            st.code(str(exc))
