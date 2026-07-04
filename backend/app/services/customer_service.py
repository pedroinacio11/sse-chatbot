class CustomerService:
    def resolve_customer_id_by_cpf(self, cpf: str | None) -> str | None:
        if not cpf:
            return None

        # Fake: qualquer CPF vira cliente-123.
        # Em produção: chamar API interna CPF -> ID Cliente.
        return "cliente-123"
