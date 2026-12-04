    try:
        await asyncio.to_thread(send_mail, event.email, "Welcome to ShopNest", TEXT)
    except Exception:
        await redis.delete(done_key)  # the email did not go: give the claim back, so the next try can send it
        raise
