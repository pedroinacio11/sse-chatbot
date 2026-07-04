from typing import Any, Dict, List


class IaraService:
    def search(self, query: str) -> List[Dict[str, Any]]:
        # Fake do SDK da IARA.
        # Em produção: usar o SDK real.
        return [
            {
                "title": "Política de atendimento - Empréstimo CLT",
                "content": (
                    "Para dúvidas sobre parcelas de contratos CLT, informe status, "
                    "data de vencimento e valor da próxima parcela quando disponíveis."
                ),
                "score": 0.94,
            },
            {
                "title": "Regra de segurança",
                "content": (
                    "Não exponha dados sensíveis completos. Responda apenas com dados necessários "
                    "para o atendimento."
                ),
                "score": 0.88,
            },
        ]
