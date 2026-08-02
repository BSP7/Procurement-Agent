import sys
import time

import requests

BASE_URL = "http://localhost:8000/api/v1/workflows"


def main():
    print("Starting E2E Workflow...")
    res = requests.post(
        f"{BASE_URL}/start", json={"request": "Buy 2 laptops for engineering team"}
    )

    if res.status_code != 200:
        print(f"Failed to start workflow: {res.text}")
        sys.exit(1)

    wf_id = res.json()["id"]
    print(f"Started Workflow ID: {wf_id}")

    status = "pending"
    attempts = 0
    while status in ["pending", "in_progress", "running"] and attempts < 20:
        time.sleep(2)
        res = requests.get(f"{BASE_URL}/{wf_id}")
        data = res.json()
        status = data.get("status", "unknown")
        current_agent = data.get("current_agent")
        print(f"Status: {status} | Current Agent: {current_agent}")
        attempts += 1

    print("\nFetching Events:")
    ev_res = requests.get(f"{BASE_URL}/{wf_id}/events")
    for ev in ev_res.json():
        print(f"- {ev['event_type']}: {ev['payload']}")

    print(f"\nFinal Workflow Status: {status}")
    if status == "failed":
        sys.exit(1)


if __name__ == "__main__":
    main()
