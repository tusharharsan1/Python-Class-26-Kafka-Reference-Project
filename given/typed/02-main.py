from contextlib import asynccontextmanager
from app.core.kafka import make_producer, make_topic, stop_producer


@asynccontextmanager
async def lifespan(app: FastAPI):
    await make_topic("user.registered")          # a fact, in the past tense
    app.state.producer = await make_producer()   # made once, and every request uses it
    yield
    await stop_producer(app.state.producer)


app = FastAPI(title="ShopNest User Auth Service", lifespan=lifespan)
