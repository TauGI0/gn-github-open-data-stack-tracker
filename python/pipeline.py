from logging_setup import get_logger
from repo_metadata_extraction import extract_repo_metadata
from dim_repo_info_insertion import insert_dim_rows
from fct_repo_metric_insertion import insert_fact_rows
import datetime as dt

label = "pipeline"

def main():
    timestamp = dt.datetime.now(dt.timezone.utc)
    logger = get_logger(timestamp, label)

    try:
        logger.info("Initiating pipeline...")
        repo_info = extract_repo_metadata(timestamp, logger)
        insert_dim_rows(repo_info, logger)
        insert_fact_rows(repo_info, logger)
        logger.info("Pipeline ran successfully.")
    except Exception:
        logger.exception("Pipeline failed.")
        raise

if __name__ == "__main__":
    main()
