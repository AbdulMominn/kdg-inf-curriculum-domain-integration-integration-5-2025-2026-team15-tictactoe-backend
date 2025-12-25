# backend/api/app.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.api.routes import router

from threading import Thread
from backend.rabbitMQ.RabbitMqConsumer import RabbitMQConsumer
from backend.rabbitMQ.handle_game_start import handle_game_start

from contextlib import asynccontextmanager

# Lifespan context for startup/shutdown
@asynccontextmanager
async def lifespan(fast: FastAPI):
    # Start RabbitMQ consumer in background thread
    def run_consumer():
        consumer = RabbitMQConsumer(
            routing_keys=["game.start"],
            on_message=handle_game_start
        )
        print("[*] Starting RabbitMQ consumer...")
        consumer.start_consuming()  # BLOCKS this thread

    thread = Thread(target=run_consumer, daemon=True)
    thread.start()

    # Yield control back to FastAPI (app runs now)
    yield

    # Optional: shutdown cleanup code can go here

# Create FastAPI app with lifespan
app = FastAPI(title="Tic Tac Toe API", lifespan=lifespan)

# Middleware & routes
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(router)