# Send a printed letter from your CRM when a deal is won

HubSpot, Salesforce, Pipedrive, Zoho or any CRM that can call a web address: the deal is won, your CRM posts the name and
address, and [MailmanAPI](https://mailmanapi.com) prints a letter and mails it by USPS. No monthly fee, free to test without an
account. Tried from start to finish in HubSpot, with a test key.

The HubSpot steps with code for a workflow, and prices: https://mailmanapi.com/guides/crm-letter-api

## A small receiver for any CRM

Your CRM posts `{"deal_id", "name", "line1", "city", "state", "zip"}` to `/deal-won?key=CRM_KEY`. The `Idempotency-Key` holds
the deal and the address: a repeated call never mails twice, and a corrected address gets its letter.

Python ([`deal_won.py`](deal_won.py)):

```python
# pip install flask mailmanapi-sdk
import os, re
from flask import Flask, request
from mailmanapi import MailmanAPI, MailmanAPIError

mailman = MailmanAPI()  # reads MAILMANAPI_KEY
app = Flask(__name__)

# Your CRM posts {"deal_id", "name", "line1", "city", "state", "zip"}
@app.post("/deal-won")
def deal_won():
    if request.args.get("key") != os.environ["CRM_KEY"]:
        return "", 401
    deal = request.get_json()
    to = {k: deal.get(k) for k in ("name", "line1", "city", "state", "zip")}
    # One letter per deal and address, however often your CRM calls
    key = re.sub(r"[^A-Za-z0-9]+", "-", f"deal-{deal['deal_id']}-{list(to.values())}")
    try:
        letter = mailman.create_mail({
            "product": "letter",
            "service": "first_class",
            "from": {"name": "Alder Bike Works", "line1": "300 S Adams St",
                     "city": "Tallahassee", "state": "FL", "zip": "32301"},
            "to": to,
            "document": {"text": f"Dear {deal['name']},\n\nThank you for choosing "
                                 "Alder Bike Works.\n\nNora Alder"},
            "reference": f"deal-{deal['deal_id']}",
            "send": True,
            "hold_on_warning": True,
            "max_total_cents": 200,
        }, idempotency_key=key)
        return {"letter_id": letter["id"]}
    except MailmanAPIError as error:
        return {"problem": str(error)}, error.status or 503
```

Node ([`deal-won.mjs`](deal-won.mjs)):

```js
// npm install express mailmanapi
import express from "express";
import { MailmanAPI } from "mailmanapi";

const mailman = new MailmanAPI(); // reads MAILMANAPI_KEY
const app = express();

// Your CRM posts { deal_id, name, line1, city, state, zip }
app.post("/deal-won", express.json(), async (req, res) => {
  if (req.query.key !== process.env.CRM_KEY) return res.sendStatus(401);
  const { deal_id, name, line1, city, state, zip } = req.body;
  // One letter per deal and address, however often your CRM calls
  const key = ["deal", deal_id, name, line1, city, state, zip].join("-").replace(/\W+/g, "-");
  try {
    const letter = await mailman.createMail({
      product: "letter",
      service: "first_class",
      from: { name: "Alder Bike Works", line1: "300 S Adams St",
              city: "Tallahassee", state: "FL", zip: "32301" },
      to: { name, line1, city, state, zip },
      document: { text: `Dear ${name},\n\nThank you for choosing Alder Bike Works.\n\nNora Alder` },
      reference: `deal-${deal_id}`,
      send: true,
      hold_on_warning: true,
      max_total_cents: 200,
    }, { idempotencyKey: key });
    res.json({ letter_id: letter.id });
  } catch (error) {
    res.status(error.status || 503).json({ problem: error.message });
  }
});

app.listen(3000);
```

`hold_on_warning` keeps a letter back when USPS doesn't know the address; the answer then says what is wrong. With a key that
starts with `mm_test_` everything runs the same, and nothing is printed or charged.

Instead of First-Class, use `"service": "certified_err"` for Certified Mail with the signed return receipt as a PDF, and raise
`max_total_cents`.
