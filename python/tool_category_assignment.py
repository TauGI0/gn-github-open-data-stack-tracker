"""
This file contains a mapping of tool repo IDs to their corresponding pre-determined categories.
Each tool ID is associated with a specific category that describes its primary function or purpose in the data ecosystem.
"""

tool_category_mapping = {
   30203935: "bi_visualization",       # Metabase
   39464018: "bi_visualization",       # Apache Superset
   371239231: "bi_visualization",      # Evidence

   53548867: "transformation",         # dbt-core
   540527604: "transformation",        # SQLMesh

   858127: "python_data_libraries",    # Pandas
   263727855: "python_data_libraries", # Polars
   138754790: "python_data_libraries", # DuckDB

   33884891: "orchestration",          # Apache Airflow
   139199684: "orchestration",         # Prefect
   131619646: "orchestration",         # Dagster

   103071520: "data_quality",          # Great Expectations
   321458274: "data_quality"           # Soda Core
}