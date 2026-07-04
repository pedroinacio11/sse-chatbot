import json
import uuid
from typing import AsyncIterator, Optional

from fastapi import APIRouter
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

from app.graph.workflow import run_chat_workflow_stream

router = APIRouter(prefix="/chat", tags=["chat"])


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
async def chat_stream(payload: ChatStreamRequest):
    conversation_id = payload.conversation_id or f"conv-{uuid.uuid4()}"
    message_id = f"msg-{uuid.uuid4()}"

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
