from pathlib import Path
from dataset_tools.scanner import DatasetScanner
from dataset_tools.exceptions import DatasetInspectorError
from dataset_tools.image_validator import ImageValidator
from dataset_tools.reporter import DatasetReporter
import logging
from logging_config import setup_logging
from datetime import datetime
import time
from config import get_config,save_config



def run_dir(output_dir:Path|str,experiment_name:str)->Path:
    run_dir=Path(output_dir)/experiment_name
    run_dir.mkdir(parents=True,exist_ok=False)
    return run_dir

def main() -> None:
    """Run the command-line inspection and export its settings and CSV reports.

    After logging is configured, record the final status and elapsed time even
    if scanning, validation, or export fails. Exceptions propagate to the caller.
    """

    config=get_config()

    save_path=run_dir(config["outputs"],config["experiment_name"])

    setup_logging(save_path, config["experiment_name"], config["log_level"])

    logger=logging.getLogger(__name__)

    start_time=time.perf_counter()

    status="Failed"

    logger.info("="*80)
    logger.info("NEW EXECUTION STARTED AT %s",config["experiment_name"])
    logger.info("Start Time: %s",datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                )
    logger.info("="*80)

    logger.info("Starting dataset inspection...")

    

    try:
        scanner = DatasetScanner(config["dataset_root"], config["extensions"],config["recursive"])
    
        image_files=scanner.scan_images()

        validator = ImageValidator()
        reporter=DatasetReporter(save_path)

        valid_count=0
        invalid_count=0

        for file in image_files:
            record=validator.validate_image(file)
            reporter.add_record(record)
            if record.valid:
                valid_count += 1
            else:
                invalid_count += 1

        save_config(config,save_path)
        reporter.save_csv()
        reporter.save_json()
        
        status="Success"

        logger.info("Dataset inspection completed.")
        logger.info("Valid: %d", valid_count)
        logger.info("Invalid: %d", invalid_count)

    except DatasetInspectorError  as e:
        logger.exception("Dataset inspection failed %s",e)
        status="Failed"
        raise

    except Exception :
        logger.exception("Unexpected error during inspection")
        raise

    finally:
        elapsed_time=time.perf_counter()-start_time

        logger.info("="*80)
        logger.info("EXECUTION FINISHED AT %s",datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        logger.info("Status:%s",status)
        logger.info("Duration: %.2f seconds",elapsed_time)
        logger.info("="*80)
        logger.info("")

    


if __name__ == "__main__":
    main()
