# GitHub Open Data Stack Tracker

An automated ETL pipeline that tracks GitHub activity for 13 open-source data engineering and analytics tools. Each run saves a timestamped snapshot, so the dataset grows over time and shows which tools are gaining or losing momentum.

**Business question:** Which open-source data and analytics tools are growing, which are declining, and what does GitHub activity suggest about where the industry is heading?

## Status

| Part | State |
|---|---|
| Extract from the GitHub API, with retries | Done |
| Load into Supabase (PostgreSQL) | Done |
| Failure handling and exit codes | Done |
| Scheduled daily run | Done (GitHub Actions cron) |
| Dashboard | Planned (Google Looker Studio) |

## Tracked Tools

| Category | Tools |
|---|---|
| BI and visualization | Metabase, Apache Superset, Evidence |
| Transformation | dbt-core, SQLMesh |
| Python data libraries | Pandas, Polars, DuckDB |
| Orchestration | Apache Airflow, Prefect, Dagster |
| Data quality | Great Expectations, Soda Core |

Tools are identified by GitHub repository ID, not by name, so a renamed or transferred repo does not break the pipeline. The ID-to-category mapping lives in `python/tool_category_assignment.py`.

## How It Works

1. **Extract:** call the GitHub REST API once per tracked repo.
2. **Load dim:** upsert tool details (name, owner, category, creation date) into the dimension table.
3. **Load fact:** insert one metrics row per repo (stars, forks, watchers, last push, last update) into the fact table.

The dim table loads first because every fact row points to it.

## Project Layout

```
python/
  pipeline.py                  Entry point. Runs extract, then load, then reports the result.
  repo_metadata_extraction.py  GitHub extraction and the retry helper.
  dim_repo_info_insertion.py   Upsert into the dimension table.
  fct_repo_metric_insertion.py Insert into the fact table.
  database_initialization.py   Creates the Supabase client from environment variables.
  logging_setup.py             Logs each run to the terminal and to a file in logs/.
  tool_category_assignment.py  Repo ID to category mapping.
sql/
  ddl_schema.sql               Table and enum definitions.
.github/workflows/
  daily-pipeline.yml           Runs the pipeline on a daily schedule or by hand.
```

## Data Model

- `github_open_data_stack_tools` (dimension): one row per tool. Primary key is the GitHub repo ID.
- `github_open_data_stack_tools_metrics` (fact): one row per tool per run. `(repo_id, extracted_at)` is unique, and all repos in a run share the same `extracted_at`.

Run `sql/ddl_schema.sql` once in the Supabase SQL editor to create both tables.

## Setup

1. Create and activate a virtual environment, then install the packages:

   ```
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

   The environment must be activated in every new terminal. Look for `(venv)` at the start of the prompt. Without it, Python cannot find the packages and fails with `ModuleNotFoundError`.

2. Create a `.env` file in the project root. It is ignored by git, so never commit it.

   ```
   GH_API_TOKEN=<GitHub personal access token>
   SUPABASE_URL=<Supabase project URL>
   SUPABASE_KEY=<Supabase API key>
   ```

## Run

```
source venv/bin/activate
python python/pipeline.py
echo $?
```

Each run prints its logs to the terminal and writes them to a file in `logs/` (ignored by git). The exit code is `0` when every repo was extracted and `1` otherwise. A scheduler uses this code to mark a run as failed.

## Schedule

GitHub Actions runs the pipeline once a day, set for 05:47 UTC. GitHub does not guarantee the start time, so a run may start hours late or be skipped.

- To run it by hand, open the **Actions** tab, select **Daily Pipeline**, and click **Run workflow**.
- To see the logs, open a run, click **run-pipeline**, and expand the **Run pipeline** step.
- The workflow needs three repository secrets: `GH_API_TOKEN`, `SUPABASE_URL`, and `SUPABASE_KEY`.
- GitHub disables scheduled workflows in public repositories after 60 days without repository activity.

## Failure Handling

**Retries.** Each repo request is retried on transient failures only:

- Retried: timeouts, connection errors, and HTTP 500, 502, 503, 504.
- Not retried: 404 and other 4xx responses. Retrying cannot fix them.
- 403 and 429 are not retried. At 13 requests a day, rate limiting is unlikely, and honoring the rate-limit headers would add code for no current benefit. Revisit this if the number of tracked repos grows.
- Up to 3 attempts per repo, waiting 2 s after the first failure and 4 s after the second. There is no wait after the last attempt.
- Each request times out after 10 s.

**Partial failures.** If a repo still fails after its retries:

1. The rest of the repos are still loaded.
2. The run then ends with an error that lists the failed IDs, and exits with `1`.

If every repo fails, nothing is loaded and the run also exits with `1`.

**Worst-case run time.** 13 repos x (3 attempts x 10 s timeout + 2 s + 4 s of waiting) is about 7.8 minutes. A normal run takes about 10 s.

## Data Notes

- A failed repo gets **no row** for that run. The pipeline never writes zeros or NULLs as placeholders, because a fake zero would look like a real drop in stars.
- The number of rows for one `extracted_at` shows how many repos succeeded. Fewer than 13 means a partial run.
- Stars and forks are running totals. When a repo is missing for a day, summing across repos shows a false dip and then a false jump.

Dashboard queries should handle this by:

1. Keeping one row per repo per day (the latest run of that day), so extra runs do not double count.
2. Detecting incomplete runs by comparing the repo count per `extracted_at` with the expected count.
3. Carrying the last known value forward for a limited number of days, or excluding incomplete days from category totals, and flagging partial days.

## Roadmap

- [x] Schedule a daily run with GitHub Actions cron (repo secrets: `GH_API_TOKEN`, `SUPABASE_URL`, `SUPABASE_KEY`).
- [ ] Build the Looker Studio dashboard.
- [ ] Optional: a run-log table that records attempted, succeeded, and failed repos for each run.

## Author

Blu (Gio Noga), 2026.
