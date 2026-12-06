from tool_category_assignment import tool_category_mapping
import requests
import dotenv
import os
import time

dotenv.load_dotenv()

GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")

headers = {
    "Authorization": f"Bearer {GITHUB_TOKEN}",
    "Accept": "application/vnd.github+json",
    "X-GitHub-Api-Version": "2022-11-28"
}

# Each request takes under 1 second on average.
REQUEST_TIMEOUT_SECONDS = 10  # A 10 s limit leaves room for slowness without letting a hang run for long.
MAX_RETRY_ATTEMPTS = 3  # For retryable errors, max attempt is 3 to allow room for intermittent failures.
BASE_WAIT = 2  # Start with 2 s wait after first attempt failure.
# 403 and 429 are excluded because the current traffic volume is unlikely to cause rate limits.
# Handling them also adds unnecessary development overhead.
SERVER_RETRYABLE_STATUS = [500, 502, 503, 504]  # Status codes that are allowed to retry.


def fetch_with_retry(repo_id, repo_api_url, logger):
    """
    Fetch a repository URL, retrying on transient failures.

    Args:
        repo_id: Tracked repository ID to be extracted.
        repo_api_url: Concatenated URL for the repository where the request will be sent.
        logger: Logger object used to record progress and failed requests.

    Returns:
        response: Response object, on success or on a non-retryable status such as 404.
        None: After exhausting max attempts.
    """
    for attempt in range(1, MAX_RETRY_ATTEMPTS + 1):
        try:
            response = requests.get(repo_api_url, headers=headers, timeout=REQUEST_TIMEOUT_SECONDS)
        except requests.exceptions.RequestException as e:
            reason = e
        else:
            if response.status_code not in SERVER_RETRYABLE_STATUS:
                return response
            reason = response.reason

        logger.warning(f"Extraction failed for tool ID: {repo_id}, Error: {reason}, Attempt No: {attempt}")
        if attempt != MAX_RETRY_ATTEMPTS:
            # Exponential backoff: BASE_WAIT * 2^(attempt - 1).
            # Attempt 1 waits 2 s, attempt 2 waits 4 s.
            delay = BASE_WAIT * (2**(attempt-1))
            logger.info(f"Retrying in {delay:.2f} seconds...")
            time.sleep(delay)
    return None


def extract_repo_metadata(timestamp, logger):
    """
    Fetch metadata for every tool in tool_category_mapping from the GitHub API.

    Args:
        timestamp: Run start time (UTC datetime), shared by all rows as extracted_at.
        logger: Logger object used to record progress and failed requests.

    Returns:
        A tuple of (repo_metadata, failed_ids).
        repo_metadata: list of dicts, one per repo that returned a 200 response.
        failed_ids: list of IDs, for repos that returned a non-200 response.
    """
    extracted_at = timestamp.isoformat()
    logger.info("Initiating metadata extraction.")

    repo_metadata = []
    failed_ids = []
    for key in tool_category_mapping:
        # Use repo ID to avoid breaking due to rename
        repo_api_url = f"https://api.github.com/repositories/{key}"
        try:
            response = requests.get(repo_api_url, headers=headers, timeout=REQUEST_TIMEOUT_SECONDS)
        except requests.exceptions.RequestException as e:
            # Catch failed extraction due to network issues.
            failed_ids.append(key)
            logger.warning(f"Extraction failed for tool ID: {key}, Error: {e}")
            # No response exists, so skip the status check below.
            continue

        if response.status_code == 200:
            data = response.json()
            repo_id = data.get("id")
            name = data.get("name")
            owner_login = data.get("owner", {}).get("login")
            category = tool_category_mapping[key]
            created_at = data.get("created_at")
            pushed_at = data.get("pushed_at")
            updated_at = data.get("updated_at")
            stargazers_count = data.get("stargazers_count")
            forks_count = data.get("forks_count")
            subscribers_count = data.get("subscribers_count")

            repo_metadata.append({
                "id": repo_id,
                "name": name,
                "owner_login": owner_login,
                "category": category,
                # All extracted repos in a run share a single timestamp.
                # Will act as part of fact table composite key and for filtering.
                "extracted_at": extracted_at,
                "created_at": created_at,
                "pushed_at": pushed_at,
                "updated_at": updated_at,
                "stargazers_count": stargazers_count,
                "forks_count": forks_count,
                "subscribers_count": subscribers_count
            })

        else:
            # A failed repo extraction gets a warning, and the run continues.
            failed_ids.append(key)
            logger.warning(f"Extraction failed for tool ID: {key}, Status Code: {response.status_code}")

    logger.info("Extraction done.")

    return repo_metadata, failed_ids

