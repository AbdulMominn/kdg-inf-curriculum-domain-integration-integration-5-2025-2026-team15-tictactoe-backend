import os
import pika
import json
import time


class RabbitMQPublisher:
    def __init__(self):
        self.connection = None
        self.channel = None
        self.exchange = "gameExchange"

        self.host = os.environ.get("RABBIT_HOST", "app_rabbitmq")
        self.port = int(os.environ.get("RABBIT_PORT", 5672))
        self.user = os.environ.get("RABBIT_USER", "user")
        self.password = os.environ.get("RABBIT_PASSWORD", "password")

    def wait_for_rabbitmq(self, retries=20, delay=5):
        credentials = pika.PlainCredentials(self.user, self.password)
        params = pika.ConnectionParameters(host=self.host, port=self.port, credentials=credentials)

        for attempt in range(retries):
            try:
                conn = pika.BlockingConnection(params)
                conn.close()
                print("[*] RabbitMQ is ready!")
                return
            except Exception as e:
                print(f"[!] RabbitMQ not ready yet ({attempt + 1}/{retries}): {e}")
                time.sleep(delay)

        raise RuntimeError("RabbitMQ unavailable after waiting")

    def connect(self):
        self.wait_for_rabbitmq()

        if self.connection and self.connection.is_open:
            return

        credentials = pika.PlainCredentials(self.user, self.password)
        params = pika.ConnectionParameters(host=self.host, port=self.port, credentials=credentials)

        for attempt in range(5):
            try:
                self.connection = pika.BlockingConnection(params)
                self.channel = self.connection.channel()
                self.channel.exchange_declare(
                    exchange=self.exchange,
                    exchange_type="topic",
                    durable=True,
                )
                return
            except Exception as e:
                print(f"RabbitMQ connection failed ({attempt + 1}/5): {e}")
                time.sleep(2)

        raise RuntimeError("RabbitMQ unavailable")

    def close(self):
        if self.connection:
            self.connection.close()

    def publish(self, routing_key: str, payload: dict):
        self.connect()

        self.channel.basic_publish(
            exchange=self.exchange,
            routing_key=routing_key,
            body=json.dumps(payload),
            properties=pika.BasicProperties(delivery_mode=2)
        )

        self.close()
