from fastapi import Header, HTTPException


def get_current_agent_id(x_agent_id: str | None = Header(default=None, alias="X-Agent-Id")) -> str:
    # Fake auth: em produção isso viria de um JWT validado, extraindo o claim do atendente.
    if not x_agent_id:
        raise HTTPException(
            status_code=401,
            detail="Header X-Agent-Id é obrigatório (identifica o atendente autenticado).",
        )
    return x_agent_id
