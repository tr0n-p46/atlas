import json
from aiokafka import AIOKafkaProducer

from app.core.config import settings

TOPIC = "document-ingestion"


class IngestionProducer:
    def __init__(self):
        self._producer: AIOKafkaProducer | None = None

    async def start(self):
        self._producer = AIOKafkaProducer(
            bootstrap_servers=settings.kafka_bootstrap_servers,
            value_serializer=lambda v: json.dumps(v).encode("utf-8"),
            key_serializer=lambda k: k.encode("utf-8") if k else None,
        )
        await self._producer.start()

    async def stop(self):
        if self._producer:
            await self._producer.stop()

    async def publish_upload_event(self, document_id: str, filename: str, storage_path: str):
        event = {
            "event_type": "document_uploaded",
            "document_id": document_id,
            "filename": filename,
            "storage_path": storage_path,
        }
        await self._producer.send_and_wait(TOPIC, value=event, key=document_id)


producer = IngestionProducer()  # module-level singleton, shared by main.py's lifespan and deps.py