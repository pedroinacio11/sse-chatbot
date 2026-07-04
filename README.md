# LangGraph + FastAPI + SSE + Streamlit — MVP

MVP simples de chatbot com:

- Backend em Python com FastAPI
- Streaming via SSE
- LangGraph com nós simples
- Integrações fake:
  - IARA SDK
  - Amazon Bedrock
  - API CPF -> customerId
  - DynamoDB de conversa/estado
  - DynamoDB operacional de contratos/parcelas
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
  -H "Content-Type: application/json" \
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
    api/chat_controller.py
    graph/
      state.py
      workflow.py
      nodes/
    services/
    repositories/
frontend/
  app.py
```

## Próximos passos

- Trocar repositórios fake por DynamoDB real com boto3
- Trocar Bedrock fake por Bedrock Runtime
- Trocar IARA fake pelo SDK real
- Adicionar Datadog APM/logs/metrics
- Adicionar Last-Event-ID para reconexão real
- Adicionar checkpointer persistente do LangGraph
