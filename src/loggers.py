from config import setting
from global_imports import (
    Any,
    Callable,
    logging, 
    logging_config,
    inspect,
    TypeVar,
    wraps
)

Function = TypeVar('Function', bound=Callable[..., Any])


logging_config.dictConfig(setting.LOGGING_CONFIG)
_logger = logging.getLogger("unexpected_error")


def unexpected_error(func: Function) -> Function:
    @wraps(func)
    def sync_wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except Exception as e:
            _logger.error(f"{func.__qualname__} - {type(e).__name__} - {e}")

    @wraps(func)
    async def async_wrapper(*args, **kwargs):
        try:
            return await func(*args, **kwargs)
        except Exception as e:
            _logger.error(f"{func.__qualname__} - {type(e).__name__} - {e}")

    return async_wrapper if inspect.iscoroutinefunction(func) else sync_wrapper
