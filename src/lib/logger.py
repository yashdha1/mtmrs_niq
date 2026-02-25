import atexit
from pathlib import Path

from loguru import logger

atexit.register(lambda: logger.complete())

BASE_DIR = Path(__file__).resolve().parent.parent.parent
LOG_DIR = BASE_DIR / "logs"
USER_LOG_DIR = LOG_DIR / "user"
DEBUG_LOG_DIR = LOG_DIR / "debug"

for directory in (LOG_DIR, USER_LOG_DIR, DEBUG_LOG_DIR):
    directory.mkdir(parents=True, exist_ok=True)

logger.remove()

def _user_filter(record):
    return record["extra"].get("logger_type") == "user"


def _debug_filter(record):
    return record["extra"].get("logger_type") == "debug"

# user logger
logger.add(
    USER_LOG_DIR / "user.log",
    format=(
        "<green>{time:YYYY-MM-DD HH:mm:ss}</green> | "
        "<level>{level: <8}</level> | "
        "<cyan>{extra[user_id]}</cyan> | "
        "<cyan>{extra[username]}</cyan> | "
        "<level>{message}</level>"
    ),
    level="INFO",
    rotation="15 MB",
    retention="7 days",
    compression="zip",
    filter=_user_filter,
    enqueue=True,
)
# debug logger
logger.add(
    DEBUG_LOG_DIR / "debug.log",
    format=(
        "<green>{time:YYYY-MM-DD HH:mm:ss.SSS}</green> | "
        "<level>{level: <8}</level> | "
        "<cyan>{extra[module]}</cyan>:"
        "<cyan>{extra[function]}</cyan>:"
        "<cyan>{line}</cyan> | "
        "<level>{message}</level>"
    ),
    level="DEBUG",
    rotation="10 MB",
    retention="7 days",
    compression="zip",
    backtrace=True,
    diagnose=True,
    filter=_debug_filter,
    enqueue=True,
)

user_logger = logger.bind(logger_type="user")
debug_logger = logger.bind(logger_type="debug")


def log_user_action(user_id: int, username: str, action: str, details: str = ""):
    """
    Logs a user-related action (login, logout, review, favorites, etc.)
    """
    message = action
    if details:
        message += f" | {details}"

    user_logger.bind(
        user_id=user_id,
        username=username,
    ).info(message)


def log_debug(level: str, module: str, function: str, message: str, exc_info: bool = False):
    """
    Generic debug logger.
    """
    debug_logger.opt(exception=exc_info).bind(
        module=module,
        function=function,
    ).log(level.upper(), message)


def log_error(module: str, function: str, message: str, exc_info: bool = True):
    log_debug("ERROR", module, function, message, exc_info=exc_info)


def log_warning(module: str, function: str, message: str):
    log_debug("WARNING", module, function, message)


def log_info(module: str, function: str, message: str):
    log_debug("INFO", module, function, message)


def log_debug_msg(module: str, function: str, message: str):
    log_debug("DEBUG", module, function, message)