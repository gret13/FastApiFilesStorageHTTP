from global_imports import (
    gethostbyname,
    gethostname,
    json,
    Path,
    StrEnum
)


class _Description(StrEnum):
    DELETE = "Удаление файла по hash с использованием Basic Auth"
    DOWNLOAD = "Скачивание файла по hash"
    UPLOAD = "Загрузка файла с использованием Basic Auth"


class _Field(StrEnum):
    CURRENT_POSITION = "current_position"
    ERROR_LOCATION = "error_location"
    DETAIL = "detail"
    DESCRIPTION = "description"
    HASH_FILE = "hash_file"
    USERNAME = "username"
    PATH = "path"
    STATUS_CODE = "status_code"
    X_FILE_PATH = "X-File-Path"
    X_FILE_SIZE = "X-File-Size"


class _Error(StrEnum):
    BAD_USER_PWD = "Invalid username or password"
    CLIENT_DISCONNECTED = "Client disconnected"
    FILE_NOT_FOUND = "File not found"
    INVALID_RANGE_HEADER = "Invalid Range header"
    NOT_USER_FILE = "You cant delete"
    NOT_CREDENTIAL = "Invalid credentials"
    RANGE_NOT_SATISFIABLE = "Requested Range Not Satisfiable"
    TOO_MUCH_DATA = "Too much data"
    WRONG_HASH = "Wrong hash"


class _Info(StrEnum):
    OK = "OK"
    UPLOAD_FILE = "Uploade a new file"


class _Warning(StrEnum):
    REPEATE_FILE = "Re-uploading the file"


class _Message:
    INFO = _Info
    ERROR = _Error
    WARNING = _Warning


class _Setting:
    DESCRIPTION = _Description
    FIELD = _Field
    MESSAGE = _Message
    
    AUTH_HEADERS = {"WWW-Authenticate": "Basic"}
    CHUNK_SIZE = 64 * 1024
    ENCODING = "UTF-8"
    ENSURE_ASCII = False
    FAST_TITLE = "FilesStorageHTTP"
    FAST_DESCRIPTION = "Сервис, который предоставит HTTP API для загрузки (upload), скачивания (download) и удаления файлов."
    HOST = gethostbyname(gethostname())
    MAX_RETRIES = 5
    PORT = 18810
    SCHEMA = "http"
    VERSION = "0.0.0.1"

    # path
    STORE_PATH = "store"
    TEMP_DIR = "temp"
    # path end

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


def init():
    Path(setting.STORE_PATH).mkdir(parents=True, exist_ok=True)
    (Path(setting.STORE_PATH) / setting.TEMP_DIR).mkdir(parents=True, exist_ok=True)

    file_db = Path(setting.STORE_PATH) / "admin.json"
    if not file_db.exists():
        with open(file_db, "w") as f:
            json.dump({}, f)

    file_db = Path(setting.STORE_PATH) / "user.json"
    if not file_db.exists():
        with open(file_db, "w") as f:
            json.dump({}, f)

init()
