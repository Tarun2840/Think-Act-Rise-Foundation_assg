import requests
from bs4 import BeautifulSoup
from datetime import datetime, timedelta
import json
import os

BASE_URL = "https://services.ecourts.gov.in/ecourtindia_v6/"

def fetch_case_details(cnr=None, case_type=None, case_no=None, year=None):
    try:
        session = requests.Session()
        if cnr:
            payload = {"cnrno": cnr, "submit": "Submit"}
            url = f"{BASE_URL}?p=casestatus"
        else:
            payload = {
                "case_type": case_type,
                "case_no": case_no,
                "case_year": year,
                "submit": "Submit"
            }
            url = f"{BASE_URL}?p=casestatus"

        res = session.post(url, data=payload, timeout=10)
        res.raise_for_status()
        soup = BeautifulSoup(res.text, "html.parser")

        case_info = soup.get_text().strip()
        return case_info if case_info else None
    except Exception as e:
        print(f"❌ Error fetching case details: {e}")
        return None


def check_listing_today(case_text):
    today = datetime.now().strftime("%d-%m-%Y")
    tomorrow = (datetime.now() + timedelta(days=1)).strftime("%d-%m-%Y")
    listed_for = None
    if today in case_text:
        listed_for = "Today"
    elif tomorrow in case_text:
        listed_for = "Tomorrow"
    return listed_for


def download_cause_list(date_str, filename="cause_list.json"):
    try:
        url = f"{BASE_URL}?p=causelist"
        res = requests.get(url, timeout=10)
        soup = BeautifulSoup(res.text, "html.parser")

        cause_entries = [e.get_text(strip=True) for e in soup.find_all("tr")]
        output = {"date": date_str, "entries": cause_entries}

        os.makedirs("output", exist_ok=True)
        with open(f"output/{filename}", "w", encoding="utf-8") as f:
            json.dump(output, f, indent=2)

        print(f"✅ Cause list saved to output/{filename}")
        return output
    except Exception as e:
        print(f"❌ Failed to fetch cause list: {e}")
        return None
