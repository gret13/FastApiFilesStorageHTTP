from config import setting
from global_imports import (
    aiofiles,
    hashlib,
    json,
    logging,
    Path
)


logger = logging.getLogger(Path(__file__).name)


def get_final_path_file(file_name: str, file_hash: str) -> Path:
    extension = Path(file_name).suffix
    file_extension = f"{file_hash}{extension}"

    subdir = file_hash[:2]
    final_dir: Path = Path(setting.STORE_PATH) / subdir
    final_dir.mkdir(parents=True, exist_ok=True)

    return str(final_dir / file_extension)


def get_hash(filename: str, username: str) -> str:
    data = f"{filename}:{username}"
    return hashlib.sha256(data.encode()).hexdigest()


def get_path_file_by_hash(file_hash) -> str:
    subdir = file_hash[:2]
    path_file_folder: Path = Path(setting.STORE_PATH) / subdir
    for file in path_file_folder.iterdir():
        if file_hash == file.stem:
            return str(file)


async def write_json(file_path: Path, datas: dict) -> None:
    json_str = json.dumps(datas, ensure_ascii=setting.ENSURE_ASCII)
    async with aiofiles.open(file_path, "w", encoding=setting.ENCODING) as f:
        await f.write(json_str)


def sync_write_json(file_path: Path, datas: dict) -> None:
    json_str = json.dumps(datas, ensure_ascii=setting.ENSURE_ASCII)
    with open(file_path, "w", encoding=setting.ENCODING) as f:
        f.write(json_str)


async def read_json(file_path: Path) -> dict:
    if not file_path.exists():
        return {}
    try:
        async with aiofiles.open(file_path, encoding=setting.ENCODING) as f:
            content = await f.read()
            return json.loads(content)
    except json.JSONDecodeError:
        logger.error(f"Invalid JSON in file: {file_path}")
        return {}


def sync_read_json(file_path: Path) -> dict:
    if not file_path.exists():
        return {}
    try:
        with open(file_path, encoding=setting.ENCODING) as f:
            return json.load(f)
    except json.JSONDecodeError:
        logger.error(f"Invalid JSON in file: {file_path}")
        return {}
