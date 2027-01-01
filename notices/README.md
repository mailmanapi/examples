# Notice to Owner and preliminary notice API

Send Florida Notices to Owner and California 20-day preliminary notices from your own software. They are the early notices a
supplier or subcontractor sends so that a construction lien (Florida) or mechanics lien (California) stays possible. One call
makes the state's form, looks up the Florida owner from the job's address, and mails every copy by USPS Certified Mail with a
return receipt. Testing is free, without an account. MailmanAPI doesn't file the lien itself.

Prices and every rule: https://mailmanapi.com/guides/notice-to-owner-api

## Make a notice for each job

Both files run as they are, with a free test key they get themselves: [`send_notices.py`](send_notices.py),
[`send-notices.mjs`](send-notices.mjs). Without `send` you get a free draft. `notice_url` is a page where a person reads the
finished notice and pays by card.

`first_day` is the real first delivery or first day of work, from the job's own records: the legal deadline counts from it. If you
don't have it, ask the person. Never guess it. Only the sample job below counts it from today, so that it keeps running.

```python
# pip install requests
import os, requests
from datetime import date, timedelta

API = "https://mailmanapi.com/v1"
KEY = os.environ.get("MAILMANAPI_KEY") or requests.post(f"{API}/test-keys").json()["key"]

# A sample job. Yours comes from your records, with its real first day.
job = {"number": "1042", "customer": "Example Builders LLC", "site": "200 S Orange Ave, Orlando, FL 32801",
       "first_day": str(date.today() - timedelta(days=3))}

notice = requests.post(f"{API}/notices", headers={
    "Authorization": f"Bearer {KEY}",
    "Idempotency-Key": f"nto-{job['number']}",  # one notice per job, however often this runs
}, json={
    "state": "FL",
    "first_day": job["first_day"],            # first delivery or first day of work, YYYY-MM-DD
    "site": job["site"],
    "hired_by": "contractor",                 # or subcontractor, sub_subcontractor
    "hired_by_name": job["customer"],
    "work": "Lumber and building materials",
    "company_name": "Example Supply Co",
    "company_address": "300 S Adams St, Tallahassee, FL 32301",
    "signer": "Maria Example",
    "reference": job["number"],
}).json()
print(notice["owner"], notice["order_by"], notice["total_cents"], notice["notice_url"])
```

```js
const API = "https://mailmanapi.com/v1";
const post = (path, body, headers = {}) => fetch(API + path, {
  method: "POST", headers: { "Content-Type": "application/json", ...headers }, body: JSON.stringify(body),
}).then(r => r.json());

const key = process.env.MAILMANAPI_KEY || (await post("/test-keys", {})).key;
// A sample job. Yours comes from your records, with its real first day.
const job = {
  number: "1042", customer: "Example Builders LLC", site: "200 S Orange Ave, Orlando, FL 32801",
  firstDay: new Date(Date.now() - 3 * 86_400_000).toISOString().slice(0, 10),
};
const notice = await post("/notices", {
  state: "FL",
  first_day: job.firstDay, // first delivery or first day of work, YYYY-MM-DD
  site: job.site,
  hired_by: "contractor", // or subcontractor, sub_subcontractor
  hired_by_name: job.customer,
  work: "Lumber and building materials",
  company_name: "Example Supply Co",
  company_address: "300 S Adams St, Tallahassee, FL 32301",
  signer: "Maria Example",
  reference: job.number,
}, { Authorization: `Bearer ${key}`, "Idempotency-Key": `nto-${job.number}` }); // one notice per job
console.log(notice.owner, notice.order_by, notice.total_cents, notice.notice_url);
```

## California 20-day preliminary notice

Use `state: "CA"` and add `price`, `contractor_address` and `lender` (`yes`, `none` or `unknown`). Send `owner_name` and
`owner_address` too: few counties in California publish owners. The full call in Python and Node:
https://mailmanapi.com/guides/california-preliminary-notice-api

## Build it into a contractor app or a lien deadline tracker

Leave out `send`. Your customer opens `notice_url`, reads the notice and pays there, so you hold no money, and the notice is in
your customer's name. `order_by` is the last safe day to order, counted from `first_day`.

## Mail it with nobody clicking

Add `"send": true` and `"max_total_cents": 5000`. It needs a live key that is allowed to send by itself, and a balance. When we
looked up the owner, the answer is the error `held_on_warning` with a `draft`: nothing went out. Approve it once the owner is
right:

```python
error = answer.get("error", {})
if error.get("code") == "held_on_warning":
    draft = error["draft"]
    sent = requests.post(f"{API}/notices/{draft['id']}/approve", headers={"Authorization": f"Bearer {KEY}"},
                         json={"approval_hash": draft["approval_hash"]}).json()
```

`"hold_on_warning": false` mails to an owner we looked up at once.

## What comes back

| Field | What it is |
| --- | --- |
| `order_by` | The last safe day to send it: the law gives 45 days in Florida and 20 in California |
| `recipients` | Everybody who gets a copy, each with its USPS tracking number once it's mailed |
| `warnings` | What to check before you approve |
| `proof_url` | One PDF for the job's file: the notice, the tracking numbers and the signed receipts |

| Error | What to do |
| --- | --- |
| `owner_needed` | No single sure owner on record, or a public one, such as a school. The message says what to do |
| `too_late` | The day for our mail has passed. You get the notice to print and hand over, as long as that still works |
| `notice_not_needed` | The law doesn't ask for one on this job |

Cancel free for 30 minutes after sending. [Webhooks](https://mailmanapi.com/developers#webhooks) say when a copy is mailed,
delivered or returned.
