# LangGraph + FastAPI + SSE + Streamlit — MVP

MVP simples de chatbot com:

- Backend em Python com FastAPI
- Streaming via SSE
- LangGraph com nós simples
- Integrações fake:
  - IARA SDK
  - Amazon Bedrock
  - API CPF -> customerId
- DynamoDB real (via boto3) para conversa/estado e dados operacionais de contratos/parcelas
- Autenticação fake por header (`X-Agent-Id`) simulando atendentes de central de atendimento
- Frontend em Streamlit consumindo SSE

## Sobre Streamlit e SSE

O Streamlit não tem suporte nativo a `EventSource` como um frontend Angular/React teria no navegador.

Mas para MVP ele funciona consumindo o endpoint SSE via:

```python
requests.post(..., stream=True)
```

Ou seja: dá para demonstrar o streaming, mas para um frontend real em produção eu usaria Angular/React com `EventSource` ou `fetch` streaming.

## Requisitos

- Python 3.12 (as versões fixadas no `requirements.txt`, como `pydantic==2.10.4`, não têm wheel pré-compilado para Python 3.14 e falham ao instalar)

## Subir o DynamoDB (Local, via Docker)

O backend usa DynamoDB real (boto3) para persistir conversas e contratos. Para desenvolvimento, use o DynamoDB Local:

```bash
docker compose up -d
```

Copie o `.env.example` para `.env` (já aponta `DYNAMODB_ENDPOINT_URL` para o Local):

```bash
cd backend
cp .env.example .env
```

Crie as tabelas e semeie os dados fake de contrato (cliente `cliente-123`):

```bash
source .venv/bin/activate
python -m scripts.bootstrap_dynamodb
```

Para usar AWS real em vez do Local, remova/comente `DYNAMODB_ENDPOINT_URL` no `.env` e garanta que as credenciais AWS estejam configuradas (env vars, profile ou IAM role) — o restante do código não muda.

## Autenticação (fake) e conversas por atendente

Cada request autenticado precisa do header `X-Agent-Id` (simula o atendente logado; em produção isso viria de um JWT validado — ver [security.py](backend/app/security.py)). A conversa é sempre vinculada ao atendente que a criou:

- `POST /conversations` — cria uma conversa nova vinculada ao `X-Agent-Id` do caller, resolve o `customer_id` a partir do CPF e retorna o `conversation_id`
- `GET /conversations?cpf=...` — lista as conversas já existentes para aquele CPF, de qualquer atendente (visão cross-atendente, útil quando dois atendentes atendem o mesmo cliente em paralelo)
- `POST /chat/stream` — exige `X-Agent-Id`; se o `conversation_id` já existir e pertencer a outro atendente, retorna `403`

```bash
# Atendente 1 cria uma conversa pro CPF
curl -X POST http://localhost:8000/conversations \
  -H "Content-Type: application/json" -H "X-Agent-Id: atendente-1" \
  -d '{"cpf":"12345678900"}'

# Atendente 2 tentando usar a conversa do atendente 1 -> 403
curl -X POST http://localhost:8000/chat/stream \
  -H "Content-Type: application/json" -H "X-Agent-Id: atendente-2" \
  -d '{"conversation_id":"<conversation_id do atendente 1>","cpf":"12345678900","message":"oi"}'
```

## Rodar backend

```bash
cd backend
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Teste:

```bash
curl http://localhost:8000/health
```

Teste SSE:

```bash
curl -N -X POST http://localhost:8000/chat/stream \
  -H "Content-Type: application/json" -H "X-Agent-Id: atendente-1" \
  -d '{"conversation_id":"conv-001","cpf":"12345678900","message":"Qual a próxima parcela do meu contrato CLT?"}'
```

## Rodar frontend

Em outro terminal:

```bash
cd frontend
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

Acesse:

```text
http://localhost:8501
```

## Rodar pelo PyCharm

1. Crie os dois venvs (comandos acima) em `backend/.venv` e `frontend/.venv`
2. `Settings > Project Structure > SDKs > +` (ou `Project Interpreter > Add Interpreter > Add Local Interpreter > Existing environment`) apontando para:
   - `backend/.venv/bin/python3`
   - `frontend/.venv/bin/python3`
3. `Run > Edit Configurations > + > Python`, crie:
   - **Backend (uvicorn)** — module: `uvicorn`, parameters: `app.main:app --reload --host 0.0.0.0 --port 8000`, working directory: `backend/`, interpreter: o do backend
   - **Frontend (streamlit)** — module: `streamlit`, parameters: `run app.py`, working directory: `frontend/`, interpreter: o do frontend
4. Rode as duas configurações (ou agrupe numa Compound Run Configuration) e acesse `http://localhost:8501`

## Gerar o desenho do grafo

Com o backend e o venv ativados:

```bash
cd backend
source .venv/bin/activate
python -c "from app.graph.workflow import graph; print(graph.get_graph().draw_mermaid())"
```

Isso imprime o diagrama em sintaxe Mermaid — cole em [mermaid.live](https://mermaid.live) para visualizar.

Para gerar um PNG direto (usa a API pública do mermaid.ink):

```bash
python -c "from app.graph.workflow import graph; graph.get_graph().draw_mermaid_png(output_file_path='graph.png')"
```

## Fluxo implementado

```text
Streamlit
  -> FastAPI /chat/stream
    -> LangGraph
      -> Carregar Conversa
      -> Resolver Cliente
      -> Consultar Contratos
      -> Consultar IARA
      -> Montar Prompt
      -> Persistir Mensagem Usuário
    -> Bedrock Fake Streaming
    -> Persistir Mensagem Assistente
    -> SSE tokens para o frontend
```

## Estrutura

```text
backend/
  app/
    main.py
    config.py
    aws.py
    security.py
    api/
      chat_controller.py
      conversation_controller.py
    graph/
      state.py
      workflow.py
      nodes/
    services/
    repositories/
  scripts/
    bootstrap_dynamodb.py
frontend/
  app.py
docker-compose.yml
```

## Próximos passos

- Trocar autenticação fake (header `X-Agent-Id`) por JWT validado de verdade
- Trocar Bedrock fake por Bedrock Runtime
- Trocar IARA fake pelo SDK real
- Adicionar Datadog APM/logs/metrics
- Adicionar Last-Event-ID para reconexão real
- Adicionar checkpointer persistente do LangGraph
