"""Run the shared search input and stream the result rows as JSON Lines."""

import json
import os
from datetime import timedelta
from decimal import Decimal
from pathlib import Path

import apify_client


def main() -> None:
    token = os.environ.get("APIFY_TOKEN")
    if not token:
        raise SystemExit("Set APIFY_TOKEN before running this example.")
    run_input = json.loads(Path(__file__).with_name("reddit-search.json").read_text("utf-8"))
    client = apify_client.ApifyClient(token=token)
    # apify-client 3 renamed timeout_secs to run_timeout
    time_limit = {"timeout_secs": 240} if apify_client.__version__.startswith("2.") else {"run_timeout": timedelta(minutes=4)}
    run = client.actor("deepmine/reddit-scraper").call(
        run_input=run_input,
        max_total_charge_usd=Decimal("0.10"),
        logger=None,
        **time_limit,
    )
    # apify-client 3 returns the run as an object, older versions as a dict
    if run is not None and not isinstance(run, dict):
        run = {"status": run.status, "defaultDatasetId": run.default_dataset_id}
    if not run or run["status"] != "SUCCEEDED" or not run["defaultDatasetId"]:
        raise SystemExit(f"Actor did not complete successfully: {run['status'] if run else 'no run'}.")
    for row in client.dataset(run["defaultDatasetId"]).iterate_items():
        print(json.dumps(row, ensure_ascii=False))


if __name__ == "__main__":
    main()
