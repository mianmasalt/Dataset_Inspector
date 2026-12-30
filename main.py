import logging
import time
from datetime import datetime
from pathlib import Path

from config import get_config, save_config
from dataset_tools.exceptions import DatasetInspectorError, OutputsPathError
from dataset_tools.pipeline import run_inspection
from logging_config import setup_logging


def create_run_dir(output_dir: Path | str, experiment_name: str) -> Path:
    """Create a new experiment directory and any missing parent directories.

    Args:
        output_dir (Path | str): Base output directory. Relative paths start
            at the current working directory.
        experiment_name (str): Name of the experiment subdirectory.

    Returns:
        Path: Path to the newly created experiment directory.

    Raises:
        OutputsPathError: If the directory already exists or cannot be created.
    """
    run_dir = Path(output_dir).expanduser() / experiment_name

    try:
        run_dir.mkdir(parents=True, exist_ok=False)

    except FileExistsError as exc:
        raise OutputsPathError(
            f"Experiment directory already exists: {run_dir}"
        ) from exc

    except OSError as exc:
        raise OutputsPathError(f"Cannot create output directory: {run_dir}") from exc

    return run_dir


def main() -> None:
    """Run the inspection and save its settings, CSV details, and JSON summary.

    Create a new experiment directory and configure logging before saving
    the settings. Log the final status and elapsed time even if saving the
    settings or running the inspection fails. Exceptions propagate to the caller.
    """

    config = get_config()

    save_path = create_run_dir(config["outputs"], config["experiment_name"])

    setup_logging(save_path, config["experiment_name"], config["log_level"])

    logger = logging.getLogger(__name__)

    start_time = time.perf_counter()

    status = "Failed"

    logger.info("=" * 80)
    logger.info("NEW EXECUTION STARTED AT %s", config["experiment_name"])
    logger.info("Start Time: %s", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    logger.info("=" * 80)

    logger.info("Starting dataset inspection...")

    try:
        save_config(config, save_path)
        run_inspection(config, save_path)

        status = "Success"

        logger.info("Dataset inspection completed.")

    except DatasetInspectorError as e:
        logger.exception("Dataset inspection failed %s", str(e))
        status = "Failed"
        raise

    except Exception:
        logger.exception("Unexpected error during inspection")
        status = "Failed"
        raise

    finally:
        elapsed_time = time.perf_counter() - start_time

        logger.info("=" * 80)
        logger.info(
            "EXECUTION FINISHED AT %s", datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        )
        logger.info("Status:%s", status)
        logger.info("Duration: %.2f seconds", elapsed_time)
        logger.info("=" * 80)
        logger.info("")


if __name__ == "__main__":
    main()
