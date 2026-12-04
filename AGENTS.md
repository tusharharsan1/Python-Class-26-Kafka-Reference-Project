# Rules for agents in this project

- An event is a fact in the past tense (`user.registered`), never a command. It has its own `event_id`, and it never has a password, a hash or a token.
- The key of an event is the id whose order matters. For users it is the user id.
- A reader does the work first and saves the bookmark after it. `enable_auto_commit` stays `False`.
- Every reader must be able to get the same event twice. Check the `event_id` before you do something that a person can see.
- A message that cannot be handled goes to the dead-letter topic, with its original bytes. Do not skip it silently, and do not retry for ever.
- Nothing in a reader may block the event loop. A blocking call goes through `asyncio.to_thread`.
- The services share the shape of the JSON, and no Python code. You may add a field to an event. Do not rename or remove one, because you do not know who reads it.
- Tests need no Kafka. Use `FakeProducer` in the user service, and the stand-ins in `notification-service/tests`.
