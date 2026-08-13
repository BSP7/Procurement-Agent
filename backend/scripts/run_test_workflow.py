import requests
import time
import sys

BASE_URL = "http://localhost:8000"

def main():
    print("Logging in as acme_requester...")
    resp = requests.post(
        f"{BASE_URL}/api/v1/token",
        data={"username": "acme_requester", "password": "password123"}
    )
    if resp.status_code != 200:
        print(f"Login failed: {resp.text}")
        sys.exit(1)
        
    token = resp.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    
    print("\nStarting Golden Workflow...")
    req_data = {
        "request": "I need 50 laptops for the new engineering team by next month."
    }
    resp = requests.post(f"{BASE_URL}/api/v1/workflows/start", json=req_data, headers=headers)
    if resp.status_code != 200:
        print(f"Workflow start failed: {resp.text}")
        sys.exit(1)
        
    wf = resp.json()
    wf_id = wf["id"]
    print(f"Workflow started with ID: {wf_id}")
    
    print("\nPolling workflow status...")
    for _ in range(15):
        time.sleep(2)
        resp = requests.get(f"{BASE_URL}/api/v1/workflows/{wf_id}", headers=headers)
        if resp.status_code == 200:
            current_wf = resp.json()
            status = current_wf.get("status")
            agent = current_wf.get("current_agent", "None")
            print(f"Status: {status}, Current Agent: {agent}")
            if status in ["completed", "failed"]:
                break
        else:
            print(f"Error fetching status: {resp.status_code} - {resp.text}")
            
    print("\nFetching workflow events...")
    resp = requests.get(f"{BASE_URL}/api/v1/workflows/{wf_id}/events", headers=headers)
    if resp.status_code == 200:
        events = resp.json()
        for e in events:
            print(f"Event: {e['event_type']} - {e['payload']}")

    print("\nFetching final report...")
    resp = requests.get(f"{BASE_URL}/api/v1/workflows/{wf_id}/report?format=md", headers=headers)
    if resp.status_code == 200:
        report = resp.json()
        print("\n=== FINAL REPORT ===")
        print(report.get("report_markdown", ""))
        print("====================\n")

if __name__ == "__main__":
    main()
