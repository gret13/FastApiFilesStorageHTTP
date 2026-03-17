from config import setting
from global_imports import (
    Depends,
    JSONResponse,
    FastAPI,
    HTTPException,
    logging,
    os,
    Path,
    Request,
    status,
    StreamingResponse,
    traceback
)
from src.db_service import (
    get_file_by_user, 
    get_path_file_by_user, 
    delete_data_files, 
    save_data_files
)
from src.fast_api_service.auth import authenticate
from src.loggers import unexpected_error
from src.utils import get_hash, get_final_path_file, get_path_file_by_hash


logger = logging.getLogger(Path(__file__).name)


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
    description=setting.FAST_DESCRIPTION,
    redoc_url=None,
    version=setting.VERSION
)


@app.delete(
    "/delete/{file_hash}",
    summary=setting.DESCRIPTION.DELETE,
    tags=["Удаление"]
)
@unexpected_error
async def delete(
    file_hash: str,
    username: str = Depends(authenticate)
):
    if not get_path_file_by_hash(file_hash):
        return JSONResponse(
            {
                setting.FIELD.DETAIL: setting.MESSAGE.ERROR.WRONG_HASH
            },
            status_code=status.HTTP_400_BAD_REQUEST
        )

    if not await get_file_by_user(username, file_hash):
        return JSONResponse(
            {
                setting.FIELD.DETAIL: setting.MESSAGE.ERROR.NOT_CREDENTIAL
            },
            status_code=status.HTTP_403_FORBIDDEN
    )

    file_path = await get_path_file_by_user(username, file_hash)
    file_path = Path(file_path)
    file_path.unlink()
    parent_dir = file_path.parent
    if parent_dir.exists() and not any(parent_dir.iterdir()):
        parent_dir.rmdir()

    await delete_data_files(file_hash, username)
    return {
        setting.FIELD.STATUS_CODE: status.HTTP_200_OK,
        setting.FIELD.DETAIL: setting.MESSAGE.INFO.OK
    }


@app.get(
    "/download/{file_hash}",
    summary=setting.DESCRIPTION.DOWNLOAD,
    tags=["Скачивание"]
)
@unexpected_error
async def download_file(request: Request, file_hash: str):
    file_path = get_path_file_by_hash(file_hash)

    if not file_path:
        return JSONResponse(
            {
                setting.FIELD.DETAIL:setting.MESSAGE.ERROR.FILE_NOT_FOUND,
            },
            status_code=status.HTTP_404_NOT_FOUND
        )
    file_size = Path(file_path).stat().st_size
    range_header = request.headers.get("range")
    start = 0
    end = file_size - 1
    if range_header:
        try:
            _, range_spec = range_header.split("=")
            start_str, end_str = range_spec.split("-")
            if start_str:
                start = int(start_str)
            if end_str:
                end = int(end_str)
        except:
            raise HTTPException(
                detail=setting.MESSAGE.ERROR.INVALID_RANGE_HEADER,
                status_code=status.HTTP_400_BAD_REQUEST
            )

    if start > end or end >= file_size:
        raise HTTPException(
            detail=setting.MESSAGE.ERROR.RANGE_NOT_SATISFIABLE,
            status_code=status.HTTP_416_RANGE_NOT_SATISFIABLE
        )
    
    def file_iterator(path, start, end):
        with open(path, "rb") as f:
            f.seek(start)
            bytes_to_read = end - start + 1

            while bytes_to_read > 0:
                read_size = min(setting.CHUNK_SIZE, bytes_to_read)
                data = f.read(read_size)
                if not data:
                    break
                yield data
                bytes_to_read -= len(data)

    headers = {
        "Accept-Ranges": "bytes",
        "Content-Length": str(end - start + 1),
        "Content-Type": "application/octet-stream",
    }
    if range_header:
        headers["Content-Range"] = f"bytes {start}-{end}/{file_size}"
        status_code = status.HTTP_206_PARTIAL_CONTENT
    else:
        status_code = status.HTTP_200_OK

    return StreamingResponse(
        file_iterator(file_path, start, end),
        status_code=status_code,
        headers=headers
    )


@app.post(
        "/upload",
        summary=setting.DESCRIPTION.UPLOAD,
        tags=["Загрузка"]
)
@unexpected_error
async def upload_file(
    request: Request,
    username: str = Depends(authenticate)
):
    client = request.client.host
    file_name = request.headers.get(setting.FIELD.X_FILE_PATH, False)
    total_size = request.headers.get(setting.FIELD.X_FILE_SIZE, False)
    if not file_name or not total_size:
        raise HTTPException(
            detail=f"{setting.FIELD.X_FILE_PATH} or {setting.FIELD.X_FILE_SIZE} required",
            status_code=status.HTTP_400_BAD_REQUEST
        )

    total_size = int(total_size)
    file_hash = get_hash(file_name, username)
    final_path = get_final_path_file(file_name, file_hash)
    final_path = Path(final_path)

    temp_file = Path(setting.STORE_PATH) / setting.TEMP_DIR / f"{file_hash}.part"
    if final_path.exists():
        return JSONResponse(
            {
                setting.FIELD.DETAIL: file_hash
            },
            status_code=status.HTTP_201_CREATED
        )

    offset = 0
    if temp_file.exists():
        offset = temp_file.stat().st_size
    bytes_written = offset
    skipped = 0
    try:
        with open(temp_file, "ab") as f:
            async for chunk in request.stream():
                if not chunk:
                    continue
                if skipped < offset:
                    need_skip = offset - skipped
                    if len(chunk) <= need_skip:
                        skipped += len(chunk)
                        continue
                    else:
                        chunk = chunk[need_skip:]
                        skipped += need_skip
                f.write(chunk)
                bytes_written += len(chunk)
    except Exception as e:
        logger.error(f"{client} - {type(e).__name__} ({e}) {str(traceback.format_exc())}")
        raise HTTPException(
            detail=setting.MESSAGE.ERROR.CLIENT_DISCONNECTED,
            status_code=status.HTTP_400_BAD_REQUEST
        )
    if bytes_written < total_size:
        return JSONResponse(
            {
                setting.FIELD.DETAIL: f"File not full. {bytes_written}/{total_size}"
            },
            status_code=status.HTTP_400_BAD_REQUEST

        )

    if bytes_written > total_size:
        raise HTTPException(
            detail=setting.MESSAGE.ERROR.TOO_MUCH_DATA,
            status_code=status.HTTP_400_BAD_REQUEST
        )
    os.rename(temp_file, final_path)
    await save_data_files(file_hash, username, str(final_path))
    return JSONResponse(
        {
            setting.FIELD.DETAIL: file_hash
        },
        status_code=status.HTTP_201_CREATED
    )
