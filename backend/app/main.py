from fastapi import FastAPI

from app.routers import courses, health

app = FastAPI(title="PAI Academy API")

app.include_router(health.router)
app.include_router(courses.router)
