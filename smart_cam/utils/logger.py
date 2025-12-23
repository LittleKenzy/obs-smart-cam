import logging
import sys
from smart_cam.config.config import config_loader

def setup_logger(name="SmartCam"):
    logger = logging.getLogger(name)
    
    log_level_str = config_loader.get("system.log_level", "INFO")
    log_level = getattr(logging, log_level_str.upper(), logging.INFO)
    
    logger.setLevel(log_level)
    
    if not logger.handlers:
        handler = logging.StreamHandler(sys.stdout)
        formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
        handler.setFormatter(formatter)
        logger.addHandler(handler)
        
    return logger

logger = setup_logger()
