FROM python:3.11-slim

WORKDIR /app

# Copy backend code
COPY docker/gitlab_image/backend .

# Install dependencies
RUN pip install --no-cache-dir fastapi uvicorn[standard] pydantic httpx psycopg2-binary pika

ENV AI_SERVICE_URL=http://ai-service:8080 \
    POSTGRES_HOST=postgres \
    POSTGRES_PORT=5432 \
    POSTGRES_DB=tictactoe \
    POSTGRES_USER=spring \
    POSTGRES_PASSWORD=spring \
    ML_API_URL=http://localhost:8001 \
    RABBIT_HOST=app_rabbitmq \
    RABBIT_PORT=5672 \
    RABBIT_USER=user \
    RABBIT_PASSWORD=password

EXPOSE 8000

CMD ["python", "-m", "uvicorn", "backend.tictactoe_api:app", "--host", "0.0.0.0", "--port", "8000"]