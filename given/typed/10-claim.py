    # Claim this event, like the lock in the Redis class: only the first claim gets an answer.
    done_key = f"welcome:{event.event_id}"
    first = await redis.set(done_key, "sent", nx=True, ex=WEEK)
    if not first:
        log.info("Already sent for event %s. Skipping.", event.event_id)
        return
