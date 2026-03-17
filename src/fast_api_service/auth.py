from config import setting
from global_imports import (
    bcrypt, status, JSONResponse,
    HTTPBasic, HTTPException, HTTPBasicCredentials,
    Depends, logging, Path
)
from src.db_service import USERS_DATA


security = HTTPBasic(auto_error=False)
logger = logging.getLogger(Path(__file__).name)


def verify_user(username: str, password: str):
    if USERS_DATA.get(username):
        if bcrypt.checkpw(password.encode("UTF-8"), USERS_DATA[username].encode("UTF-8")):
            return True
    return False



def authenticate(credentials: HTTPBasicCredentials = Depends(security)):
    if not credentials:
        logger.warning(setting.MESSAGE.ERROR.NOT_CREDENTIAL)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=setting.MESSAGE.ERROR.BAD_USER_PWD,
            headers=setting.AUTH_HEADERS,
        )
    
    username = credentials.username
    password = credentials.password

    if not verify_user(username, password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=setting.MESSAGE.ERROR.BAD_USER_PWD,
            headers=setting.AUTH_HEADERS,
        )
    
    return username
