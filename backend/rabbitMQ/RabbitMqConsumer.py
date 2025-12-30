import os
import pika
import json
import time

class RabbitMQConsumer:
    def __init__(self, routing_keys: list[str], on_message):

        self.connection = None
        self.channel = None
        self.exchange = "gameExchange"
        self.routing_keys = routing_keys

        self.on_message = on_message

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

        credentials = pika.PlainCredentials(self.user, self.password)
        params = pika.ConnectionParameters(host=self.host, port=self.port, credentials=credentials)

        for attempt in range(5):
            try:
                self.connection = pika.BlockingConnection(params)
                self.channel = self.connection.channel()
                self.channel.exchange_declare(
                    exchange=self.exchange,
                    exchange_type="topic",
                    durable=True
                )
                return
            except Exception as e:
                print(f"RabbitMQ connection failed ({attempt + 1}/5): {e}")
                time.sleep(5)

        raise RuntimeError("RabbitMQ unavailable")

    def start_consuming(self):
        self.connect()

        # Create a random queue (auto-delete)
        result = self.channel.queue_declare(queue="", exclusive=True)
        queue_name = result.method.queue

        # Bind the queue to the exchange for each routing key
        for key in self.routing_keys:
            self.channel.queue_bind(exchange=self.exchange, queue=queue_name, routing_key=key)

        print(f"[x] Waiting for messages: {self.routing_keys}")

        def callback(ch, method, properties, body):
            try:
                payload = json.loads(body)
                print(f"[x] Received {method.routing_key}: {payload}")
                self.on_message(payload)
            except Exception as e:
                print(f"[!] Failed to handle message: {e}")

        self.channel.basic_consume(queue=queue_name, on_message_callback=callback, auto_ack=True)
        self.channel.start_consuming()