import logging
import sys
import os
from datetime import datetime

def SetupLogging(WorkspaceRoot=None, log_level=logging.INFO):
    """
    Set up logging configuration for the root logger.
    
    Args:
        WorkspaceRoot (str, optional): Root directory for log files. If None, logs to console only.
        log_level (int, optional): Logging level. Defaults to INFO.
    """
    # Get the root logger
    Logger = logging.getLogger()
    Logger.setLevel(log_level)
    
    # Clear any existing handlers
    if Logger.handlers:
        Logger.handlers.clear()
    
    # Console handler
    ConsoleHandler = logging.StreamHandler(sys.stdout)
    ConsoleHandler.setLevel(log_level)
    ConsoleFormatter = logging.Formatter('%(levelname)s - %(message)s')  # Clean for INFO
    ConsoleHandler.setFormatter(ConsoleFormatter)
    Logger.addHandler(ConsoleHandler)
    
    # File handler (if workspace is provided)
    if WorkspaceRoot:
        # Create logs directory if it doesn't exist
        LogDir = os.path.join(WorkspaceRoot, 'logs')
        if not os.path.exists(LogDir):
            os.makedirs(LogDir)
        
        # Create log filename with TimeStamp
        TimeStamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        LogFileName = f'SrcReleaseTool_{TimeStamp}.log'
        LogFilePath = os.path.join(LogDir, LogFileName)
        
        # File handler
        FileFormatter = logging.Formatter(
                                    '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
                                    datefmt='%Y-%m-%d %H:%M:%S'
                                )
        FileHandler = logging.FileHandler(LogFilePath, mode='w', encoding='utf-8')
        FileHandler.setLevel(log_level)
        FileHandler.setFormatter(FileFormatter)
        Logger.addHandler(FileHandler)
        
        Logger.info(f"Logging to file: {LogFilePath}")
    

