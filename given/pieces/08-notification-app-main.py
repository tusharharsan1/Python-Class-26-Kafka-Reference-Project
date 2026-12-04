import asyncio
import logging

from aiokafka import AIOKafkaConsumer

from app.config import settings
from app.events import UserRegistered
from app.mailer import send_mail

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s", datefmt="%H:%M:%S")
logging.getLogger("aiokafka").setLevel(logging.WARNING)
log = logging.getLogger("notification-service")

TEXT = "Hi, your ShopNest account is ready. Happy shopping!"


async def handle(message) -> None:
    """The work for one message: read the event, send the welcome email."""
    event = UserRegistered.model_validate_json(message.value)
    log.info("Read the event of user %s from partition %s at offset %s", event.user_id, message.partition, message.offset)

    await asyncio.to_thread(send_mail, event.email, "Welcome to ShopNest", TEXT)
    log.info("Welcome email sent to %s", event.email)


async def main() -> None:
    consumer = AIOKafkaConsumer(
        "user.registered",
        bootstrap_servers=settings.kafka_servers,
        group_id="notification-service",  # the name of our team
        auto_offset_reset="earliest",     # a new team starts at the oldest message, not only at new ones
        enable_auto_commit=False,         # we save the bookmark ourselves, after the work
    )
    await consumer.start()
    log.info("Waiting for messages")
    try:
        async for message in consumer:
            await handle(message)
            await consumer.commit()       # the bookmark: the work for this message is done
    finally:
        await consumer.stop()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        log.info("Stopped")
