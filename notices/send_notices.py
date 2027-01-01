"""Make a Florida Notice to Owner for each job. Runs as it is: without MAILMANAPI_KEY it takes a free test key."""
import json, os, urllib.error, urllib.request
from datetime import date, timedelta

API = "https://mailmanapi.com/v1"


def call(path, body=None, key=None, idempotency_key=None):
    headers = {"Content-Type": "application/json", "User-Agent": "notice-example/1.0"}
    if key:
        headers["Authorization"] = f"Bearer {key}"
    if idempotency_key:
        headers["Idempotency-Key"] = idempotency_key
    request = urllib.request.Request(API + path, json.dumps(body or {}).encode(), headers, method="POST")
    try:
        return json.load(urllib.request.urlopen(request, timeout=60))
    except urllib.error.HTTPError as error:
        return json.load(error)


KEY = os.environ.get("MAILMANAPI_KEY") or call("/test-keys")["key"]

# A sample job. Yours come from your records, each with its real first day: the legal deadline counts from it.
jobs = [{"number": "1042", "first_day": str(date.today() - timedelta(days=3)), "customer": "Example Builders LLC",
         "site": "301 S Monroe St, Tallahassee, FL 32301",
         # Leave the owner out, and we look it up in the county's property records.
         "owner_name": "Example Owner LLC", "owner_address": "500 S Bronough St, Tallahassee, FL 32399"}]

for job in jobs:
    notice = call("/notices", {
        "state": "FL",
        "first_day": job["first_day"],      # first delivery or first day of work, YYYY-MM-DD
        "site": job["site"],
        "hired_by": "contractor",           # who ordered from you
        "hired_by_name": job["customer"],
        "owner_name": job["owner_name"],
        "owner_address": job["owner_address"],
        "work": "Lumber and building materials",
        "company_name": "Example Supply Co",
        "company_address": "300 S Adams St, Tallahassee, FL 32301",
        "signer": "Maria Example",
        "reference": job["number"],
    }, KEY, f"nto-{job['number']}")
    if "error" in notice:
        print(job["number"], notice["error"]["code"], notice["error"]["message"])
    else:
        print(job["number"], "order by", notice["order_by"], "|", notice["total_cents"], "cents |", notice["notice_url"])
