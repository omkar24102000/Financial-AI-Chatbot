# Financial AI Assistant — Docker

## Services
- Streamlit UI: http://localhost:8501
- FastAPI: http://localhost:8000
- FastAPI docs: http://localhost:8000/docs
- Qdrant dashboard/API: http://localhost:6333/dashboard

## Setup
1. Install Docker Engine and the Docker Compose plugin.
2. Copy `.env.example` to `.env`.
3. Set a strong `JWT_SECRET_KEY`. Add `GEMINI_API_KEY` and `TWELVE_DATA_API_KEY` if you use those integrations.
4. Put your Gmail OAuth files in `data/secrets/` if Gmail MCP is enabled. Do not commit these files.
5. From this directory run:

   ```bash
   docker compose up --build
   ```

6. Open http://localhost:8501.

Stop services with `docker compose down`. Persistent named volumes retain Qdrant data, SQLite/application data, and the Hugging Face model cache. To remove persisted data too, use `docker compose down -v` (destructive).

## Ollama
This Compose file expects Ollama to run on the Docker host at port 11434. On the host, start Ollama and pull the model your code uses:

```bash
ollama pull qwen3:4b
```

The container reaches the host Ollama service using `host.docker.internal`. If Ollama is not installed/running, Gemini must be configured and reachable for LLM calls.

## PDF files
The app's configured PDF path is `data/uploads/financial_rag_test_scenarios.pdf`. Create `data/uploads/` and place your PDF there. The `app_data` volume persists `/app/data`.

## Important code issues found in the uploaded source
The Docker setup does not fix existing application logic. Before expecting signup/login to work, reconcile `src/api.py` with `src/auth/signup.py` and `src/auth/login.py`: the API calls `signup_user(email, password)` and expects a `{success, message, user_id, account_id, email}` result, but the uploaded `signup.py` defines a FastAPI endpoint-style function taking one Pydantic request object and returns a different response shape. The frontend also expects `account_id` on signup. Review the login function/API response contract too.

`src/rag_ingestion_pipeline/qdrant_store.py` was updated in this bundle to read `QDRANT_URL` from the environment instead of hardcoding localhost. `src/front_end/auth_ui.py` was updated to read `API_URL` from the environment so it can reach the `api` Compose service.

## Security
- Never put `.env`, Gmail `token.json`, OAuth `credentials.json`, database files, or uploaded financial PDFs into Git.
- Do not run `docker compose down -v` unless you intend to delete the named volumes.
