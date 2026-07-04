from typing import Any, Dict, List, Optional, TypedDict


class ChatState(TypedDict, total=False):
    conversation_id: str
    message_id: str
    cpf: Optional[str]
    customer_id: Optional[str]

    user_message: str
    history: List[Dict[str, Any]]

    contracts_summary: Dict[str, Any]
    retrieved_documents: List[Dict[str, Any]]

    final_prompt: str
    answer: str

    model: str
    input_tokens: int
    output_tokens: int

    status: str
    error: Optional[str]
