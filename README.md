# ShopNest: Kafka, events between services

Two services of ShopNest at the end of the Kafka class. Python 3.14, FastAPI, aiokafka 0.15, Kafka 4.4, MySQL 8, Redis 8 and Mailpit.

- The **user service** writes one event, `user.registered`, when a person signs up. It does not know who reads it.
- The **notification service** reads the event and sends the welcome email. It is a small Python program with no web part and no database.
- A message that cannot be handled moves to the topic `user.registered-dlt`, and the next message goes on.
- The same event two times is still one email, because Redis remembers the id of every event for a week.

## What is in it

| Folder | What it is |
|---|---|
| `user-auth-service/` | The user service of the OAuth class, plus the event |
| `notification-service/` | The new service, finished |
| `given/` | The files of the class. Start with `given/README.md` |
| `AGENTS.md` | The rules for a coding agent that works on events |

| File that this class added or changed | What it does | Part |
|---|---|---|
| `user-auth-service/app/core/config.py` | The address of Kafka | 7 |
| `user-auth-service/app/core/kafka.py` | Makes the topic and the producer, and stops the producer without waiting for ever | 7 |
| `user-auth-service/app/main.py` | Starts and stops the producer with the service | 7 |
| `user-auth-service/app/events.py` | The event `UserRegistered` | 8 |
| `user-auth-service/app/services/user_events.py` | Sends the event, with the user id as the key | 8 |
| `user-auth-service/app/services/auth_service.py`, `app/core/security.py` | Signup saves the user, then sends the event | 8 |
| `notification-service/app/main.py` | Reads, sends the email, saves the bookmark. Three tries and the dead-letter topic. One email for each event | 9, 11, 12 |

## Run it

You need Kafka on port 9092, Redis on 6379, Mailpit (SMTP on 1025, the inbox on http://localhost:8025) and MySQL.

```bash
# terminal 1: Kafka, in the folder kafka_2.13-4.4.0 (the first time only: format the storage, see the script)
bin/kafka-server-start.sh config/server.properties

# terminal 2: the user service, on port 8001
cd user-auth-service
pip install -r requirements-dev.txt
export DATABASE_URL=mysql+asyncmy://root:<password>@127.0.0.1:3306/userauthservice
export GOOGLE_CLIENT_ID=... GOOGLE_CLIENT_SECRET=... SESSION_SECRET=$(openssl rand -hex 32)   # any text is fine if you do not use the Google login
alembic upgrade head
uvicorn app.main:app --port 8001

# terminal 3: the notification service. Start it after the user service, which makes the topic
cd notification-service
pip install -r requirements-dev.txt
python -m app.main
```

Sign up a person, and look at http://localhost:8025:

```bash
curl -s -X POST localhost:8001/api/v1/auth/signup -H "Content-Type: application/json" -d '{"email":"neha@example.com","password":"password123"}'
```

## Test it

```bash
cd user-auth-service && pytest -q        # 23 tests. Needs MySQL, but no Kafka
cd notification-service && pytest -q     # 6 tests. Needs nothing: no Kafka, no Redis, no mail server
```

## The numbers that we measured

On one laptop (Apple M4, Python 3.14, aiokafka 0.15.0, Kafka 4.4.0 with one broker), on 4 December 2026:

- The keys `asha`, `kabir` and `meera` go to the partitions 0, 1 and 2 of a topic with 3 partitions. The user ids 1 to 5 go to 0, 2, 2, 1 and 0.
- Three signups while the reader is down: lag 1 in each of the three partitions. After the start, the three emails are there in about 3 seconds.
- A message that is not JSON: the first version of the reader stops, and it stops again after every start.
- Kafka is down: signup still answers 201, in about 0.05 seconds. The event waits in the memory of the user service, and it is lost when that service stops before Kafka is back.
- A reader that blocks the event loop for 15 seconds: Kafka thinks it is dead and gives its message to another reader, so the work is done twice.

## What the library does by itself, and what we write

| Setting | aiokafka does | We write |
|---|---|---|
| `acks` of the producer | `1`, only the leader | `"all"`, every in-sync copy |
| `enable_idempotence` of the producer | `False` | `True` |
| `enable_auto_commit` of the consumer | `True`, a bookmark every 5 seconds | `False`, we save it after the work |
| `auto_offset_reset` of the consumer | `"latest"` | `"earliest"`, a new team starts at the oldest message |

## What is still open

The user service saves the user in MySQL and then sends the event to Kafka. These are two writes, and nothing makes them happen together. The outbox pattern closes this gap. It is the third homework of the class.
