import asyncio
from typing import AsyncIterator


class BedrockService:
    async def stream_answer(self, prompt: str) -> AsyncIterator[str]:
        # Fake do Bedrock Streaming.
        # Em produção: trocar pelo Bedrock Runtime com streaming.
        answer = (
            "Encontrei um contrato CLT ativo. "
            "A próxima parcela em aberto vence em 15/07/2026, "
            "no valor de R$ 350,75. "
            "Posso também consultar mais detalhes do contrato se necessário."
        )

        for token in answer.split(" "):
            await asyncio.sleep(0.08)
            yield token + " "
