from database_initialization import supabase

def insert_dim_rows(repo_info, logger):
    logger.info("Initiating repo information import...")
    dim_repo_info = [{
        key: info[key] for key in ["id","name","owner_login","category","created_at"]} for info in repo_info  
    ]
    response = (
    supabase.table("github_open_data_stack_tools")
    .upsert(dim_repo_info, on_conflict="id")
    .execute()
    )
    logger.info("Repo information import done.")