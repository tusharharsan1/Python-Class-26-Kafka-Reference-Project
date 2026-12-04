async def handle_or_move(message, producer: AIOKafkaProducer) -> None:
    """Three tries, one second apart. A message that still fails goes to the dead-letter topic, and we go on."""
    for attempt in (1, 2, 3):
        try:
            return await handle(message)
        except ValidationError as error:   # a broken message: another try cannot repair it
            problem = error
            break
        except Exception as error:         # the mail server may be down for a moment, so try again
            problem = error
            log.warning("Try %s of 3 failed: %s", attempt, error)
            await asyncio.sleep(1)

    await producer.send_and_wait(
        DEAD_LETTERS,
        key=message.key,
        value=message.value,               # the original bytes, not one letter changed
        partition=message.partition,
        headers=[("original-topic", message.topic.encode()), ("error", type(problem).__name__.encode())],
    )
    log.error("Moved partition %s offset %s to %s: %s", message.partition, message.offset, DEAD_LETTERS, type(problem).__name__)
