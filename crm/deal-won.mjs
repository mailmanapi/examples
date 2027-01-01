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
