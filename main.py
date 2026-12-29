from pathlib import Path
from dataset_tools.scanner import DatasetScanner
from dataset_tools.exceptions import DatasetInspectorError
from dataset_tools.ImageValidator import ImageValidator
from dataset_tools.reporter import DatasetReporter
import logging
from logging_config import setup_logging
from datetime import datetime
import time
from config import get_config,save_config


def main():
    """Run the command-line inspection and export its settings and CSV reports.

    After logging is configured, record the final status and elapsed time even
    if scanning, validation, or export fails. Exceptions propagate to the caller.
    """

    config=get_config()

    
    setup_logging(Path(config["outputs"]), config["experiment_name"], config["log_level"])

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
    
        images_files=scanner.scan_images()

        validator = ImageValidator(images_files)
        images_detail,broken_images=validator.validate_image()

        valid_count=len(images_detail)
        invalid_count=len(broken_images)

        reporter=DatasetReporter(config["outputs"])
        for img in images_detail:
            reporter.add_record(img)

        for bro in broken_images:
            reporter.add_record(bro)


       

        save_config(config)
        reporter.save_csv()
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
        elasped_time=time.perf_counter()-start_time

        logger.info("="*80)
        logger.info("EXECUTION FINISHED AT %s",datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        logger.info("Status:%s",status)
        logger.info("Duration: %.2f seconds",elasped_time)
        logger.info("="*80)
        logger.info("")

    


if __name__ == "__main__":
    main()
