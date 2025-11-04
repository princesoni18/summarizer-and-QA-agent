import logging
import sys
from datetime import datetime
from pathlib import Path
import re

class UnicodeHandler:
    """Handle Unicode characters for Windows console compatibility"""
    
    @staticmethod
    def sanitize_message(message: str) -> str:
        """Remove or replace Unicode characters that cause issues on Windows console"""
        if sys.platform != "win32":
            return message
        
        # Define emoji to ASCII replacements
        emoji_replacements = {
            '🚀': '[START]',
            '✅': '[OK]',
            '❌': '[ERROR]',
            '🤖': '[AGENT]',
            '📁': '[FOLDER]',
            '📤': '[UPLOAD]',
            '🔍': '[SEARCH]',
            '📏': '[SIZE]',
            '📊': '[DATA]',
            '💾': '[SAVE]',
            '🔄': '[PROCESS]',
            '❓': '[QUESTION]',
            '📝': '[NOTE]',
            '📋': '[RESPONSE]',
            '🔵': '[INFO]',
            '🟡': '[WARN]',
            '🔴': '[ERROR]',
            '⚠️': '[WARNING]',
            '💡': '[TIP]',
            '🎯': '[TARGET]',
            '📈': '[STATS]',
            '🔧': '[CONFIG]',
            '🌐': '[WEB]',
            '📊': '[CHART]',
            '🔐': '[SECURE]',
        }
        
        # Replace known emojis
        for emoji, replacement in emoji_replacements.items():
            message = message.replace(emoji, replacement)
        
        # Remove any remaining Unicode characters that might cause issues
        # This regex removes characters outside the basic multilingual plane
        message = re.sub(r'[^\x00-\x7F\u00C0-\u00FF\u0100-\u017F\u0180-\u024F\u1E00-\u1EFF]', '[?]', message)
        
        return message

class CustomFormatter(logging.Formatter):
    """Custom formatter with colors and detailed formatting"""
    
    # Color codes
    GREY = "\x1b[38;21m"
    BLUE = "\x1b[34;21m"
    GREEN = "\x1b[32;21m"
    YELLOW = "\x1b[33;21m"
    RED = "\x1b[31;21m"
    BOLD_RED = "\x1b[31;1m"
    RESET = "\x1b[0m"
    
    FORMATS = {
        logging.DEBUG: GREY + "%(asctime)s - %(name)s - %(levelname)s - %(message)s" + RESET,
        logging.INFO: BLUE + "%(asctime)s - %(name)s - %(levelname)s - %(message)s" + RESET,
        logging.WARNING: YELLOW + "%(asctime)s - %(name)s - %(levelname)s - %(message)s" + RESET,
        logging.ERROR: RED + "%(asctime)s - %(name)s - %(levelname)s - %(message)s" + RESET,
        logging.CRITICAL: BOLD_RED + "%(asctime)s - %(name)s - %(levelname)s - %(message)s" + RESET
    }
    
    def format(self, record):
        # Sanitize message for Windows console compatibility
        record.msg = UnicodeHandler.sanitize_message(str(record.msg))
        
        log_fmt = self.FORMATS.get(record.levelno)
        formatter = logging.Formatter(log_fmt, datefmt='%Y-%m-%d %H:%M:%S')
        return formatter.format(record)

class WindowsConsoleHandler(logging.StreamHandler):
    """Custom handler that sanitizes Unicode for Windows console"""
    
    def emit(self, record):
        try:
            # Sanitize the message before emitting
            if sys.platform == "win32":
                record.msg = UnicodeHandler.sanitize_message(str(record.msg))
                # Also sanitize any args if present
                if record.args:
                    sanitized_args = []
                    for arg in record.args:
                        if isinstance(arg, str):
                            sanitized_args.append(UnicodeHandler.sanitize_message(arg))
                        else:
                            sanitized_args.append(arg)
                    record.args = tuple(sanitized_args)
            
            super().emit(record)
        except (UnicodeEncodeError, UnicodeDecodeError):
            # If we still get Unicode errors, fall back to ASCII-only output
            try:
                record.msg = str(record.msg).encode('ascii', errors='replace').decode('ascii')
                super().emit(record)
            except Exception:
                # Last resort: print a simple error message
                print(f"Logging error: Unable to encode message")

def setup_logger(name: str = "SummarizerAgent", level: int = logging.INFO, log_to_file: bool = True):
    """
    Setup a custom logger with console and file handlers
    
    Args:
        name: Logger name
        level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        log_to_file: Whether to also log to file
    
    Returns:
        Configured logger instance
    """
    
    logger = logging.getLogger(name)
    logger.setLevel(level)
    
    # Clear existing handlers to avoid duplicates
    logger.handlers.clear()
    
    # Console handler with Unicode safety for Windows
    console_handler = WindowsConsoleHandler(sys.stdout)
    console_handler.setLevel(level)
    
    # Use appropriate formatter based on platform
    if sys.platform == "win32":
        plain_formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        console_handler.setFormatter(plain_formatter)
    else:
        console_handler.setFormatter(CustomFormatter())
    
    logger.addHandler(console_handler)
    
    # File handler (optional)
    if log_to_file:
        # Create logs directory if it doesn't exist
        log_dir = Path("logs")
        log_dir.mkdir(exist_ok=True)
        
        # Create log file with timestamp
        log_file = log_dir / f"app_{datetime.now().strftime('%Y%m%d')}.log"
        
        file_handler = logging.FileHandler(log_file)
        file_handler.setLevel(logging.DEBUG)  # File gets all levels
        file_formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(funcName)s:%(lineno)d - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        file_handler.setFormatter(file_formatter)
        logger.addHandler(file_handler)
    
    return logger

def log_function_call(logger):
    """Decorator to log function calls with parameters and execution time"""
    def decorator(func):
        def wrapper(*args, **kwargs):
            start_time = datetime.now()
            logger.info(f"🔵 Calling {func.__name__} with args: {args[1:] if args else []}, kwargs: {kwargs}")
            
            try:
                result = func(*args, **kwargs)
                execution_time = (datetime.now() - start_time).total_seconds()
                logger.info(f"✅ {func.__name__} completed successfully in {execution_time:.2f}s")
                return result
            except Exception as e:
                execution_time = (datetime.now() - start_time).total_seconds()
                logger.error(f"❌ {func.__name__} failed after {execution_time:.2f}s: {str(e)}")
                raise
        
        return wrapper
    return decorator

def log_exception(logger):
    """Decorator to log exceptions with full traceback"""
    def decorator(func):
        def wrapper(*args, **kwargs):
            try:
                return func(*args, **kwargs)
            except Exception as e:
                logger.exception(f"Exception in {func.__name__}: {str(e)}")
                raise
        return wrapper
    return decorator

class SafeLogger:
    """Wrapper for logger that ensures Windows console safety"""
    
    def __init__(self, logger):
        self.logger = logger
        
    def _safe_message(self, message):
        """Ensure message is safe for Windows console"""
        if isinstance(message, str):
            return UnicodeHandler.sanitize_message(message)
        return str(message)
        
    def info(self, message):
        self.logger.info(self._safe_message(message))
        
    def error(self, message):
        self.logger.error(self._safe_message(message))
        
    def warning(self, message):
        self.logger.warning(self._safe_message(message))
        
    def debug(self, message):
        self.logger.debug(self._safe_message(message))
        
    def critical(self, message):
        self.logger.critical(self._safe_message(message))
        
    def exception(self, message):
        self.logger.exception(self._safe_message(message))

# Create a global logger instance
_base_logger = setup_logger("SummarizerAgent", logging.INFO)
app_logger = SafeLogger(_base_logger)