"""Mail a Certified letter in one call, with nobody clicking. Python 3.8+, standard library only.

Needs MAILMANAPI_KEY. With a test key this runs for free and nothing is mailed. With a live key it mails a real letter
and pays from your balance: add funds at https://mailmanapi.com/account, create a live key, and turn on "Send without
human approval" with a monthly cap.
"""
import json
import os
import urllib.error
import urllib.request

INVOICE = "1042"  # yours: whatever this letter is about

body = {
    "send": True,             # mail it now; without this you get a free draft
    "max_total_cents": 1500,  # never pay more than this for it
    "product": "letter",
    "service": "certified_err",
    "to": {"name": "R. Okafor", "line1": "700 Poplar St", "city": "Macon", "state": "GA", "zip": "31201"},
    "from": {"name": "Sam Rivera", "line1": "206 Washington St SW", "city": "Atlanta", "state": "GA", "zip": "30334"},
    "document": {"text": "Dear R. Okafor,\n\nInvoice 1042 is 30 days past due.\n\nSam Rivera"},
    "reference": f"INV-{INVOICE}",
}
req = urllib.request.Request("https://mailmanapi.com/v1/mail", data=json.dumps(body).encode(), headers={
    "Content-Type": "application/json",
    "Authorization": f"Bearer {os.environ['MAILMANAPI_KEY']}",
    # The same key always means the same letter, so running this twice never mails twice.
    "Idempotency-Key": f"invoice-{INVOICE}-past-due",
})
try:
    with urllib.request.urlopen(req) as res:
        letter = json.load(res)
except urllib.error.HTTPError as err:
    error = json.load(err)["error"]
    print(f"Not mailed. {error['code']}: {error['message']} {error['fix']}")
    if error.get("draft"):
        print("A person can still pay for it here:", error["draft"]["approval_url"])
    raise SystemExit(1)

print(f"{letter['id']} is {letter['state']}: ${letter['total_cents'] / 100:.2f}. Cancel free until {letter['cancel_until']}.")
