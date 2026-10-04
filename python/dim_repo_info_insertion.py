from database_initialization import supabase

def insert_dim_rows(repo_info, logger):
    """
    Upsert repo details into the dim table, overwriting existing rows with the same id.

    Args:
        repo_info: List of dicts returned by extract_repo_metadata.
        logger: Logger object used to record progress.
    """
    logger.info("Initiating repo information import.")
    dim_repo_info = [{
        key: info[key] for key in ["id","name","owner_login","category","created_at"]} for info in repo_info
    ]
    response = (
        supabase.table("github_open_data_stack_tools")
        # Upsert, Type 1 SCD: the dim table holds current state, so a re-run overwrites it
        .upsert(dim_repo_info, on_conflict="id")
        .execute()
    )
    row_count = len(response.data)

    logger.info(f"Upserted {row_count} rows into the dim table.")
