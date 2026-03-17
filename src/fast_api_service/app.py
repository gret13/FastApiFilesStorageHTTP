from config import setting
from global_imports import (
    FastAPI, Request, status,
    UploadFile, FileResponse, JSONResponse,
    File, Depends
)
from src.loggers import unexpected_error
from src.fast_api_service.auth import authenticate


_openapi = FastAPI.openapi
def openapi(self: FastAPI):
    _openapi(self)

    for _, method_item in self.openapi_schema.get('paths').items():
        for _, param in method_item.items():
            responses = param.get('responses')
            # remove 422 response, also can remove other status code
            if '422' in responses:
                del responses['422']

    return self.openapi_schema


FastAPI.openapi = openapi
app = FastAPI(
    title=setting.FAST_TITLE,
    description=setting.FAST_DESCRIPTION
)


@app.delete(
    "/delete/{file_hash}",
    summary=setting.DESCRIPTION.DELETE,
    tags=["Удаление"]
)
async def delete(
    file_hash: str,
    username: str = Depends(authenticate)
):
    pass


@app.get(
    "/download/{file_hash}",
    summary=setting.DESCRIPTION.DOWNLOAD,
    tags=["Скачивание"]
)
async def download(file_hash: str):
    pass


@app.post(
    "/upload", 
    summary=setting.DESCRIPTION.UPLOAD,
    tags=["Загрузка"]
)
async def upload(
    request: Request,
    file: UploadFile = File(...),
    username: str = Depends(authenticate)

):
    """Загружает файл. Требует Basic Auth. Возвращает хэш файла."""
    pass
