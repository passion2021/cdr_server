from fastapi import FastAPI
from loguru import logger
from settings import *
from exc_handler import exception_handlers
import uvicorn
from urls import register_routers
from db.conn import connect

logger.add(f"{LOG_DIR}/app.log", rotation="1 week", retention="1 month", compression="zip")
app = FastAPI(title="cdr server", exception_handlers=exception_handlers)
register_routers(app)
if __name__ == '__main__':
    uvicorn.run(app, host="127.0.0.1", port=18001)
    # uvicorn main:app --host 0.0.0.0 --port 18001 --reload
