// test-letter.mjs: Node 18 or later, nothing to install, no account. Nothing is printed or charged.
async function call(path, body, key = "") {
  const response = await fetch("https://mailmanapi.com/v1" + path, {
    method: "POST",
    headers: { "Content-Type": "application/json", Authorization: `Bearer ${key}`, "Idempotency-Key": crypto.randomUUID() },
    body: JSON.stringify(body),
  });
  if (!response.ok) throw new Error(await response.text());
  return response.json();
}

const { key } = await call("/test-keys", {});
let letter = await call("/mail", {
  product: "letter",
  service: "first_class",
  from: { name: "Alder Bike Works", line1: "200 E Colfax Ave", city: "Denver", state: "CO", zip: "80203" },
  to: { name: "Nora Feld", line1: "1600 Pennsylvania Ave NW", city: "Washington", state: "DC", zip: "20500" },
  document: { text: "Dear Nora,\n\nYour bike is ready.\n\nAlder Bike Works" },
  send: true,
}, key);
letter = await call(`/mail/${letter.id}/simulate`, { to: "mailed" }, key);

console.log(letter.id, letter.state, `$${(letter.total_cents / 100).toFixed(2)}`);
console.log("The pages:", letter.preview_url);
