"""Барлық v1 роутерлерін бір жерге жинайтын орталық модуль."""
from fastapi import APIRouter

from app.api.v1 import ai, auth, courses, lessons, progress, submissions, tasks, users

api_router = APIRouter()

api_router.include_router(auth.router)
api_router.include_router(users.router)
api_router.include_router(courses.router)
api_router.include_router(lessons.router)
api_router.include_router(tasks.router)
api_router.include_router(submissions.router)
api_router.include_router(progress.router)
api_router.include_router(ai.router)
