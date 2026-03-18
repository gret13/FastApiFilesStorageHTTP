from config import setting
from global_imports import logging, uvicorn
from src.fast_api_service.app import app


logger = logging.getLogger("app")


def main():
    logger.info(f"start  {setting.HOST}:{setting.PORT}")
    uvicorn.run(
        app=app,
        host=setting.HOST,
        port=setting.PORT,
        log_level=logging.CRITICAL,
        log_config=setting.LOGGING_CONFIG
    )


if __name__ == "__main__":
    main()
