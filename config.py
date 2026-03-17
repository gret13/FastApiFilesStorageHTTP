from global_imports import (
    gethostbyname,
    gethostname,
    StrEnum
)


class _Field(StrEnum):
    pass


class _Error(StrEnum):
    BAD_USER_PWD = "Invalid username or password"
    FILE_NOT_FOUND = "File not found"
    NOT_USER_FILE = "You cant delete"
    NOT_CREDENTIAL = "Invalid credentials"


class _Info(StrEnum):
    OK = "OK"


class _Message:
    INFO = _Info
    ERROR = _Error


class _Setting:
    FIELD = _Field
    MESSAGE = _Message
    
    AUTH_HEADERS = {"WWW-Authenticate": "Basic"}
    ENCODING = "UTF-8"
    ENSURE_ASCII = False
    FAST_TITLE = "FilesStorageHTTP"
    FAST_DESCRIPTION = "Сервис, который предоставит HTTP API для загрузки (upload), скачивания (download) и удаления файлов."
    HOST = gethostbyname(gethostname())
    PORT = 18810

    # logging
    LOGGING_CONFIG = {
        'version': 1,
        'disable_existing_loggers': False,
        'formatters': {
            'default': {
                'format': '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
                'datefmt': '%Y-%m-%d %H:%M:%S'
            }
        },
        'handlers': {
            'console': {
                'class': 'logging.StreamHandler',
                'level': 'INFO',
                'formatter': 'default',
                'stream': 'ext://sys.stdout'
            },
            'file': {
                'class': 'logging.FileHandler',
                'level': 'INFO',
                'formatter': 'default',
                'filename': 'app.log',
                'encoding': ENCODING
            }
        },
        'root': {
            'level': 'INFO',
            'handlers': ['console', 'file']
        }
    }
    # logging end


setting = _Setting()
