import uuid
from typing import List, Optional

from fastapi import APIRouter, Depends
from pydantic import BaseModel

from app.repositories.conversation_repository import ConversationRepository
from app.security import get_current_agent_id
from app.services.customer_service import CustomerService

router = APIRouter(prefix="/conversations", tags=["conversations"])

repo = ConversationRepository()
customer_service = CustomerService()


class CreateConversationRequest(BaseModel):
    cpf: Optional[str] = None


class ConversationResponse(BaseModel):
    conversation_id: str
    agent_id: str
    customer_id: Optional[str] = None


class ConversationSummary(BaseModel):
    conversation_id: str
    agent_id: Optional[str] = None
    customer_id: Optional[str] = None
    status: Optional[str] = None


@router.post("", response_model=ConversationResponse)
def create_conversation(
    payload: CreateConversationRequest,
    agent_id: str = Depends(get_current_agent_id),
):
    conversation_id = f"conv-{uuid.uuid4()}"
    customer_id = customer_service.resolve_customer_id_by_cpf(payload.cpf)

    repo.create_conversation(conversation_id, agent_id, customer_id)

    return ConversationResponse(
        conversation_id=conversation_id,
        agent_id=agent_id,
        customer_id=customer_id,
    )


@router.get("", response_model=List[ConversationSummary])
def list_conversations_by_customer(
    cpf: str,
    agent_id: str = Depends(get_current_agent_id),
):
    # Visão cross-atendente: qualquer atendente autenticado pode ver quem mais
    # já conversou com esse cliente (mas não o conteúdo de uma conversa alheia).
    customer_id = customer_service.resolve_customer_id_by_cpf(cpf)
    items = repo.list_conversations_by_customer(customer_id)

    return [
        ConversationSummary(
            conversation_id=item["conversation_id"],
            agent_id=item.get("agent_id"),
            customer_id=item.get("customer_id"),
            status=item.get("status"),
        )
        for item in items
    ]
