from fastapi import FastAPI
from app.routers.tasks import router as task_router
from app.routers.users import router as user_router
from app.core.logging_config import logger


app = FastAPI()
# Testing feature branch
logger.info("FastAPI application started successfully.")

@app.get("/")
def root():
  return {"message": "Task Manager API", "version": "1.0.0"}

app.include_router(task_router)
app.include_router(user_router)




