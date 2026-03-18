from config import setting
from global_imports import logging, Path
from src.utils import read_json, sync_read_json, sync_write_json, write_json


logger = logging.getLogger(Path(__file__).name)


USERS_DATA = {
    "admin": "$2b$12$ho4.U54LQJRmKSna0eXwe.O1/8v2t/XRsS.y2YiNIFxsvi/ISnGou",
    "user": "$2b$12$O0ACsJODe2o0MOQsEq7m1Of1.PA/PML2pp/fs.I4PZ7oYZUO/KOfa"
}


async def get_path_file(hash: str) -> str:
    """Поиск файла отновисительно subdir=hash[:2]"""
    path_store = Path(setting.STORE_PATH)
    subdir = hash[:2]

    if not (path_store / subdir).exists():
        return ""
    
    for file in (path_store / subdir).iterdir():
        if hash == file.stem:
            return str(file)
    
    return ""


async def get_file_by_user(username: str, hash: str) -> bool:
    path_file = Path(setting.STORE_PATH) / f"{username}.json"
    data_user = await read_json(path_file)
    if data_user.get(hash):
        return True
    return False


async def get_path_file_by_user(username: str, hash: str) -> str:
    path_file = Path(setting.STORE_PATH) / f"{username}.json"
    data_user = await read_json(path_file)
    if data_user.get(hash):
        return data_user[hash][setting.FIELD.PATH]
    return ""


async def get_progress_download_data(path_file: str) -> int:
    # data = await read_json(path_file)
    data = sync_read_json(path_file)
    if data.get(setting.FIELD.CURRENT_POSITION):
        return data[setting.FIELD.CURRENT_POSITION]
    return 0


async def delete_data_files(hash: str, username: str):
    path_file = Path(setting.STORE_PATH) / f"{username}.json"
    data_user = await read_json(path_file)
    if data_user.get(hash):
        del data_user[hash]
    await write_json(path_file, data_user)


async def save_data_files(hash: str, username: str, path_hash_file: str) -> None:
    path_file = Path(setting.STORE_PATH) / f"{username}.json"
    data_user = await read_json(path_file)
    data_user.update(
        {
            hash: {
                setting.FIELD.USERNAME: username,
                setting.FIELD.PATH: path_hash_file
            }
        }
    )
    await write_json(path_file, data_user)


async def save_download_chunk_data(path_file: str, datas: dict) -> None:
    sync_write_json(path_file, datas)
