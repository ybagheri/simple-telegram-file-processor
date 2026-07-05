import logging
from pathlib import Path
from config import PATHS

_loggers = {}

def get_logger(name: str) -> logging.Logger:
    if name in _loggers:
        return _loggers[name]
    
    logger = logging.getLogger(name)
    logger.setLevel(logging.DEBUG)
    
    log_dir = PATHS["logs"]
    log_dir.mkdir(parents=True, exist_ok=True)
    
    fh = logging.FileHandler(log_dir / f"{name.replace('.', '_')}.log")
    fh.setLevel(logging.DEBUG)
    
    ch = logging.StreamHandler()
    ch.setLevel(logging.INFO)
    
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    fh.setFormatter(formatter)
    ch.setFormatter(formatter)
    
    logger.addHandler(fh)
    logger.addHandler(ch)
    
    _loggers[name] = logger
    return logger
