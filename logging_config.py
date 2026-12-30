import logging
from logging.handlers import RotatingFileHandler


def setup_logging(output_dir, log_name, log_level="INFO"):
    """Configure console and rotating file logs for an inspection.

    Each log file has a 5 MiB rotation threshold and up to three backups.
    Existing root handlers take precedence. Pillow logs are limited to
    warnings and higher levels.

    Args:
        output_dir (Path): Existing directory for the log file.
        log_name (str): File name without the .log suffix.
        log_level (str): Uppercase logging level, such as INFO or DEBUG.

    Raises:
        AttributeError: If log_level does not name an attribute of logging.
        OSError: If the log file cannot be opened.
    """

    # Create a rotating file handler
    logging.basicConfig(
        level=getattr(logging, log_level),
        format=("%(asctime)s | %(levelname)s | %(name)s | %(message)s"),
        datefmt="%Y-%m-%d %H:%M:%S",
        handlers=[
            logging.StreamHandler(),
            RotatingFileHandler(
                output_dir / f"{log_name}.log",
                maxBytes=5 * 1024 * 1024,
                backupCount=3,
                encoding="utf-8",
            ),
        ],
    )
    logging.getLogger("PIL").setLevel(logging.WARNING)
