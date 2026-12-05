"""Price a Certified letter, then make a free draft with MailmanAPI. Python 3.8+, standard library only.

Nothing is mailed or charged until a person opens approval_url and pays. Replace the addresses and text.
"""
import json
import time
import urllib.error
import urllib.request

API = "https://mailmanapi.com"


def call(path, body, headers=None):
    req = urllib.request.Request(API + path, data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json", **(headers or {})})
    try:
        with urllib.request.urlopen(req) as res:
            return json.load(res)
    except urllib.error.HTTPError as err:
        error = json.load(err)["error"]
        # Every error says how to fix the call.
        raise SystemExit(f"{error['code']}: {error['message']}\nFix: {error['fix']}")


quote = call("/v1/quotes", {"product": "letter", "service": "certified_err", "pages": 1})
print(f"Price: ${quote['total_cents'] / 100:.2f}")

draft = call("/v1/mail", {
    "product": "letter",
    "service": "certified_err",
    "to": {"name": "R. Okafor", "line1": "700 Poplar St", "city": "Macon", "state": "GA", "zip": "31201"},
    "from": {"name": "Sam Rivera", "line1": "206 Washington St SW", "city": "Atlanta", "state": "GA", "zip": "30334"},
    "document": {"text": "Dear R. Okafor,\n\nThis letter is sent by Certified Mail.\n\nSam Rivera"},
}, {"Idempotency-Key": f"example-{int(time.time())}"})  # reuse the key on a retry so it never makes two drafts

print(f"Draft {draft['id']}: ${draft['total_cents'] / 100:.2f}")
print("Approve and pay:", draft["approval_url"])
print("Track it:", draft["mail_url"])
