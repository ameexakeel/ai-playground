from fastapi import FastAPI
from app.api.router import router
from app.api.exception_handlers import register_exception_handler

def create_app():
    app = FastAPI(
        title="AI Playground",
        version="1.0.0"
    )

    register_exception_handler(app)

    app.include_router(router=router)

    return app

app = create_app()