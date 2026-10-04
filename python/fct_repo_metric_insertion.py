from database_initialization import supabase

def insert_fact_rows(repo_info, logger):
    """
    Insert one metrics row per repo into the fact table.

    Args:
        repo_info: List of dicts returned by extract_repo_metadata.
        logger: Logger object used to record progress.
    """
    logger.info("Initiating repo metrics import.")
    fact_repo_metric = [{"repo_id": info["id"],
                        "extracted_at": info["extracted_at"],
                        "pushed_at": info["pushed_at"],
                        "updated_at": info["updated_at"],
                        "stargazers_count": info["stargazers_count"],
                        "forks_count": info["forks_count"],
                        "subscribers_count": info["subscribers_count"]
                        } for info in repo_info]

    response = (
        supabase.table("github_open_data_stack_tools_metrics")
        # The fact table adds a new row every run, which builds the history
        .insert(fact_repo_metric)
        .execute()
    )

    row_count = len(response.data)

    logger.info(f"Inserted {row_count} rows into the fact table.")
