# test_letter.py: nothing to install, no account. Nothing is printed or charged.
import json, urllib.request, uuid

def call(path, body, key=""):
    headers = {"Content-Type": "application/json", "Authorization": f"Bearer {key}",
               "Idempotency-Key": str(uuid.uuid4())}
    request = urllib.request.Request("https://mailmanapi.com/v1" + path, json.dumps(body).encode(), headers)
    return json.load(urllib.request.urlopen(request))

key = call("/test-keys", {})["key"]
letter = call("/mail", {
    "product": "letter",
    "service": "first_class",
    "from": {"name": "Alder Bike Works", "line1": "200 E Colfax Ave", "city": "Denver", "state": "CO", "zip": "80203"},
    "to": {"name": "Nora Feld", "line1": "1600 Pennsylvania Ave NW", "city": "Washington", "state": "DC", "zip": "20500"},
    "document": {"text": "Dear Nora,\n\nYour bike is ready.\n\nAlder Bike Works"},
    "send": True,
}, key)
letter = call(f"/mail/{letter['id']}/simulate", {"to": "mailed"}, key)

print(letter["id"], letter["state"], f"${letter['total_cents'] / 100:.2f}")
print("The pages:", letter["preview_url"])
