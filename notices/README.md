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
# notice["status"]       "draft"
# notice["owner"]        {"name": "...", "address": "...", "from_record": "The county's property record has the owner as ..."}
# notice["order_by"]     "2027-02-04", a date: the last safe day to order
# notice["total_cents"]  2400
# notice["notice_url"]   "https://mailmanapi.com/notice/job_EXAMPLE.TOKEN", where a person reads it and pays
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
// notice.status       "draft"
// notice.owner        { name: "...", address: "...", from_record: "The county's property record has the owner as ..." }
// notice.order_by     "2027-02-04", a date: the last safe day to order
// notice.total_cents  2400
// notice.notice_url   "https://mailmanapi.com/notice/job_EXAMPLE.TOKEN", where a person reads it and pays
```

## The answer to POST /v1/notices

A real answer, `201`, from January 1, 2027, for a first day of December 29, 2026 (test key, owner given, ids shortened). `order_by` is a
date: the last safe day to order. `total_cents` is the price of every copy together, in whole US cents.

```json
{
  "id": "job_EXAMPLE",
  "object": "notice",
  "mode": "test",
  "status": "draft",
  "state": "FL",
  "reference": "1042",
  "site": "301 S Monroe St, Tallahassee, FL 32301",
  "first_day": "2026-12-29",
  "owner": {
    "name": "Example Owner LLC",
    "address": "500 S Bronough St, Tallahassee, FL 32399",
    "from_record": null
  },
  "recipients": [
    {
      "mail_id": "mp_EXAMPLE",
      "role": "Owner",
      "name": "Example Owner LLC",
      "address": "500 S Bronough St, Tallahassee, FL 32399",
      "state": "draft",
      "tracking_number": null,
      "total_cents": 2400
    }
  ],
  "total_cents": 2400,
  "order_by": "2027-02-04",
  "deadline": "Order by Thu, Feb 4. It has to be in the mail by Sun, Feb 7, 40 days after your first day, and reach the owner before their final payment. Then it counts from the day it’s mailed, even if nobody signs (section 713.18). The days in between are for weekends, holidays and USPS’s first scan. Mailed after day 40, it has to arrive by Fri, Feb 12, your day 45.",
  "warnings": [],
  "approval_hash": "1e816e44…",
  "notice_url": "https://mailmanapi.com/notice/job_EXAMPLE.TOKEN",
  "pdf_url": "https://mailmanapi.com/notice/job_EXAMPLE.TOKEN/notice.pdf",
  "proof_url": null,
  "cancel_until": null
}
```

## California 20-day preliminary notice

California needs your own estimate for all your work on the job, the contractor's address, and whether there is a lender (`yes`, `none` or `unknown`).
Send the owner too: few counties in California publish owners. Goes on from the Python above:

```python
california = requests.post(f"{API}/notices", headers={
    "Authorization": f"Bearer {KEY}",
    "Idempotency-Key": "ca-1043",
}, json={
    "state": "CA",
    "first_day": job["first_day"],            # the real one, from the job's records
    "site": "1 Dr Carlton B Goodlett Pl, San Francisco, CA 94102",
    "hired_by": "contractor",
    "hired_by_name": "Example Builders LLC",
    "contractor_address": "100 Van Ness Ave, San Francisco, CA 94102",
    "owner_name": "Example Owner LLC",
    "owner_address": "455 Golden Gate Ave, San Francisco, CA 94102",
    "lender": "none",                         # ask, don't guess
    "price": "12000",                         # your own estimate for all your work on this job
    "work": "Lumber and building materials",
    "company_name": "Example Supply Co",
    "company_address": "200 N Spring St, Los Angeles, CA 90012",
    "signer": "Maria Example",
    "reference": "1043",
}).json()
print([r["role"] for r in california["recipients"]], california["order_by"], california["total_cents"])
# ["Owner", "Direct contractor"] "2027-01-15" 3700      order_by is a date: the last safe day to order
```

The same in Node, and every field: https://mailmanapi.com/guides/california-preliminary-notice-api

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
| `order_by` | A date, YYYY-MM-DD: the last safe day to order. The law gives 45 days in Florida and 20 in California |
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
