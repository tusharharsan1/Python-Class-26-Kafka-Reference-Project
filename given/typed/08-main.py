    await make_topic(DEAD_LETTERS)
    producer = AIOKafkaProducer(bootstrap_servers=settings.kafka_servers, acks="all", enable_idempotence=True)
    await producer.start()
