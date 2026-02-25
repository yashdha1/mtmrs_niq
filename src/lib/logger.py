import sys
from pathlib import Path
from loguru import logger

# current dictory logs
LOG_DIR = Path(__file__).resolve().parent.parent.parent / "logs"
LOG_DIR.mkdir(exist_ok=True)

USER_LOG_DIR = LOG_DIR / "user"
DEBUG_LOG_DIR = LOG_DIR / "debug"
USER_LOG_DIR.mkdir(exist_ok=True)
DEBUG_LOG_DIR.mkdir(exist_ok=True)


def setup_user_logger():
    """
    like login, logout, reviews, favorites, etc.
    """
    user_logger = logger.bind(name="user")
    
    # Remove default handler
    user_logger.remove()
    
    # Add file handler for user logs with rotation
    user_logger.add(
        USER_LOG_DIR / "user_{time}.log",
        format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{extra[user_id]}</cyan> | <cyan>{extra[username]}</cyan> | <level>{message}</level>",
        level="INFO",
        rotation="15 MB",
        retention="7 days",
        compression="zip",
        serialize=False,
        backtrace=False,
        diagnose=False,
        enqueue=True,  # Thread-safe logging
    )
    
    # Add console handler for important user actions
    user_logger.add(
        sys.stdout,
        format="<green>{time:HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{extra[username]}</cyan> | <level>{message}</level>",
        level="INFO",
        serialize=False,
    )
    
    return user_logger


def setup_debug_logger():
    """
    Configure logger for debug information (DEBUG level).
    Logs database operations, redis connections, errors, exceptions, etc.
    """
    debug_logger = logger.bind(name="debug")
    
    # Remove default handler
    debug_logger.remove()
    
    # Add file handler for debug logs with rotation
    debug_logger.add(
        DEBUG_LOG_DIR / "debug_{time}.log",
        format="<green>{time:YYYY-MM-DD HH:mm:ss.SSS}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> | <level>{message}</level>",
        level="DEBUG",
        rotation="10 MB",
        retention="7 days",
        compression="zip",
        serialize=False,
        backtrace=True,
        diagnose=True,
        enqueue=True,  # Thread-safe logging
    )
    
    return debug_logger


# Initialize loggers
# just pass this 
user_logger = setup_user_logger()
debug_logger = setup_debug_logger()


# Convenience functions
def log_user_action(user_id: int, username: str, action: str, details: str = ""):
    """
    Log a user action.
    
    Args:
        user_id: The user's ID
        username: The username
        action: The action performed (e.g., "LOGIN", "ADD_REVIEW")
        details: Additional details about the action
    """
    message = f"{action}"
    if details:
        message += f" | {details}"
    
    user_logger.bind(user_id=user_id, username=username).info(message)


def log_debug(level: str, module: str, function: str, message: str, exc_info: bool = False):
    """
    Log debug information.
    
    Args:
        level: Log level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        module: Module name
        function: Function name
        message: Debug message
        exc_info: Whether to include exception info
    """
    debug_logger.opt(exception=exc_info).bind(
        module=module, function=function
    ).log(level, message)


def log_error(module: str, function: str, message: str, exc_info: bool = True):
    log_debug("ERROR", module, function, message, exc_info=exc_info)


def log_warning(module: str, function: str, message: str):
    log_debug("WARNING", module, function, message)


def log_info(module: str, function: str, message: str):
    log_debug("INFO", module, function, message)


def log_debug_msg(module: str, function: str, message: str):
    log_debug("DEBUG", module, function, message)