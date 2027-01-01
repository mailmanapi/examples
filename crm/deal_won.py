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
