import logging
from pathlib import Path

def get_logger(timestamp, label):
    """
    Create a logger that writes to logs/<label>_<timestamp>.log.

    Args:
        timestamp: Run start time (UTC datetime) used in the log file name.
        label: Short script name used for the file name and the logger name.

    Returns:
        A configured logger object.
    """
    # Convert datetime timestamp into a string format
    stamp = timestamp.strftime("%Y%m%d_%H%M%S")

    # Navigate to root dir to always generate logs in the same location
    script_path = Path(__file__).resolve()
    root_dir = script_path.parent.parent

    # Create logs folder
    log_dir = root_dir / "logs"
    log_dir.mkdir(parents=True, exist_ok=True)

    # Build the log file name and path
    log = log_dir / f"{label}_{stamp}.log"

    # Get INFO and above level logs from source script
    logger = logging.getLogger(label.upper())
    logger.setLevel(logging.INFO)

    # Add format and specify output location for logs
    formatter = logging.Formatter("%(asctime)s %(levelname)s %(name)s %(message)s")
    file_handler = logging.FileHandler(log, mode="a")

    # Apply log format
    file_handler.setFormatter(formatter)

    # Point logger where to store logs
    logger.addHandler(file_handler)

    # Return the configured logger for other scripts to use
    return logger