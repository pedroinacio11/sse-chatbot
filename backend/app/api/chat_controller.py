import json
import uuid
from typing import AsyncIterator, Optional

from botocore.exceptions import ClientError
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

from app.graph.workflow import run_chat_workflow_stream
from app.repositories.conversation_repository import ConversationRepository
from app.security import get_current_agent_id

router = APIRouter(prefix="/chat", tags=["chat"])

conversation_repo = ConversationRepository()


def _ensure_conversation_ownership(conversation_id: str, agent_id: str) -> None:
    owner_agent_id = conversation_repo.get_conversation_owner(conversation_id)

    if owner_agent_id is None:
        try:
            conversation_repo.create_conversation(conversation_id, agent_id)
        except ClientError as exc:
            if exc.response["Error"]["Code"] != "ConditionalCheckFailedException":
                raise
            owner_agent_id = conversation_repo.get_conversation_owner(conversation_id)
            if owner_agent_id != agent_id:
                raise HTTPException(
                    status_code=403,
                    detail="Essa conversa pertence a outro atendente.",
                )
        return

    if owner_agent_id != agent_id:
        raise HTTPException(status_code=403, detail="Essa conversa pertence a outro atendente.")


class ChatStreamRequest(BaseModel):
    conversation_id: Optional[str] = Field(default=None)
    cpf: Optional[str] = Field(default=None)
    message: str


def sse_event(event: str, data: dict, event_id: Optional[str] = None) -> str:
    lines = []
    if event_id:
        lines.append(f"id: {event_id}")
    lines.append(f"event: {event}")
    lines.append(f"data: {json.dumps(data, ensure_ascii=False)}")
    return "\n".join(lines) + "\n\n"


@router.post("/stream")
async def chat_stream(payload: ChatStreamRequest, agent_id: str = Depends(get_current_agent_id)):
    conversation_id = payload.conversation_id or f"conv-{uuid.uuid4()}"
    message_id = f"msg-{uuid.uuid4()}"

    _ensure_conversation_ownership(conversation_id, agent_id)

    async def event_generator() -> AsyncIterator[str]:
        yield sse_event(
            event="metadata",
            event_id="0",
            data={
                "conversation_id": conversation_id,
                "message_id": message_id,
                "status": "started",
            },
        )

        event_index = 1

        try:
            async for item in run_chat_workflow_stream(
                conversation_id=conversation_id,
                message_id=message_id,
                cpf=payload.cpf,
                user_message=payload.message,
            ):
                if item["type"] == "token":
                    yield sse_event(
                        event="token",
                        event_id=str(event_index),
                        data={"content": item["content"]},
                    )
                    event_index += 1

                elif item["type"] == "status":
                    yield sse_event(
                        event="status",
                        event_id=str(event_index),
                        data={"status": item["status"]},
                    )
                    event_index += 1

                elif item["type"] == "done":
                    yield sse_event(
                        event="done",
                        event_id=str(event_index),
                        data=item["data"],
                    )

        except Exception as exc:
            yield sse_event(
                event="error",
                event_id=str(event_index),
                data={
                    "message": "Erro ao processar a mensagem.",
                    "detail": str(exc),
                },
            )

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )
