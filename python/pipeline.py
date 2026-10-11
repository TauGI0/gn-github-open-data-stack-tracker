from logging_setup import get_logger
from repo_metadata_extraction import extract_repo_metadata
from dim_repo_info_insertion import insert_dim_rows
from fct_repo_metric_insertion import insert_fact_rows
import datetime as dt

label = "pipeline"

def main():
    """
    Run the full pipeline: extract, load dim rows, then load fact rows.

    Dim rows load first because fact rows reference them. Any error is logged and re-raised.
    """
    timestamp = dt.datetime.now(dt.timezone.utc)
    logger = get_logger(timestamp, label)

    try:
        logger.info("Initiating pipeline.")
        repo_metadata, failed_ids = extract_repo_metadata(timestamp, logger)
        extracted_count = len(repo_metadata)
        failure_count = len(failed_ids)
        # Dim must come before fact, because repo_id points at the dim ID
        insert_dim_rows(repo_metadata, logger)
        insert_fact_rows(repo_metadata, logger)

        if failed_ids:
            logger.error("Repository metadata extraction incomplete.")
            raise RuntimeError(f"Extraction incomplete: {failure_count} of {extracted_count + failure_count} repos failed, IDs: {failed_ids}")
        else:
            logger.info("Pipeline ran successfully.")
    except Exception:
        logger.exception("Pipeline failed.")
        # Re-throws so a scheduler sees the run as failed
        raise

if __name__ == "__main__":
    main()
