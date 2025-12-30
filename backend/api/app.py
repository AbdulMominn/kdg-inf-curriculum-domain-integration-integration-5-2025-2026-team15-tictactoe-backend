# backend/api/app.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.api.routes import router
import os
from datetime import datetime

from threading import Thread
from backend.rabbitMQ.RabbitMqConsumer import RabbitMQConsumer
from backend.rabbitMQ.handle_game_start import handle_game_start
from backend.rabbitMQ import publisher


# Start RabbitMQ consumer in background thread
def run_consumer():
    consumer = RabbitMQConsumer(
        routing_keys=["game.start"],
        on_message=handle_game_start
    )

    print("[*] Publishing the GameRegisteredMessage")
    registration_id = os.getenv("GAME_REGISTRATION_ID")
    publisher.publish(
        routing_key="game.registered",
        payload={
            "registrationId": registration_id,
            "frontendUrl": "http://localhost:3000/tictactoe",
            "pictureUrl": "https://drive.google.com/uc?export=view&id=1U0N_E2jNrQ3zRK_u_AgTCcTgUyF98bUa",
            "availableAchievements": [
                {
                    "code": "Loser",
                    "description": "Lose for the first time."
                },
                {
                    "code": "Winner",
                    "description": "Win for the first time."
                },
                {
                    "code": "Tie",
                    "description": "Get a Tie for the first time."
                },
                {
                    "code": "Play_For_X",
                    "description": "Play for X for the first time."
                },
                {
                    "code": "Play_For_O",
                    "description": "Play for O for the first time."
                }
            ],
            "messageType": "GAME_REGISTERED",
            "timestamp": datetime.now().timestamp()
        }
    )

    print("[*] Starting RabbitMQ consumer...")
    consumer.start_consuming()

thread = Thread(target=run_consumer, daemon=True)
thread.start()

# Create FastAPI app with lifespan
app = FastAPI(title="Tic Tac Toe API")

# Middleware & routes
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(router)