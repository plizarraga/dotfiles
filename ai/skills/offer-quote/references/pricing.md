# Pricing, guarantee, and conditions

One rule for every client and every kind of project, so prices stay fair against the market and keep a margin. The rule proposes; the user approves or overrides before the offer is written. [scripts/price.py](../scripts/price.py) computes every number in this file. Its tests pin the rule to [assets/example-offer.md](../assets/example-offer.md): a change to the rule changes this file, the script, and the example together.

## Inputs

- **Market**: the top of the market range for this kind of project, implementation and monthly fee, in USD, from [market.md](market.md).
- **Cost**: the seller's hours for this client (see Cost below).
- **L**: the cost of doing nothing, in MXN per year, from the client's real numbers. It sets no price; it runs the payback test.
- **FX**: Banxico's FIX rate on the quote date, with its date.
- **Third-party costs**: what the client pays others each month to run the system, in USD (see below).

## The rule

Each price is the higher of two candidates, rounded:

| Price | From the market | From the cost | Rounding |
| --- | --- | --- | --- |
| Implementation | Market top × 1.3 | Implementation cost ÷ 0.7 | Nearest US$500 |
| Monthly fee | Market top × 1.3 | Monthly cost ÷ 0.7 | Nearest US$50 |

- **× 1.3** is the premium over what the market charges, for a system that does more and runs on the seller's own code. The offer earns it in "Por qué va a funcionar": the client sees what it gets, never the premium.
- **÷ 0.7** keeps a 30 % margin over the seller's cost. Rounding moves it a few points; the script reports the real margin.

When the cost sets the price, the delivery is bigger than what the market range prices. Show the user which candidate set each price.

## Cost

- **Loaded rate** = US$45 × 1.3 = US$58.50 an hour.
- **Implementation cost** = (implementation hours + bonus hours) × loaded rate. Estimate the implementation hours from a task list for this client (catalog and sites set up, Meta number onboarding, calendars, test with the team, training, fixes), and show the list for the user to correct. Bonus hours come from [bonuses.md](bonuses.md).
- **Monthly cost** = support hours × loaded rate + platform hours × loaded rate ÷ clients on the platform + hosting share.
  - **Support hours**: about 2 a month per client: the weekly review (15 min × 4.3 weeks = 1.1 h), bugs (about 0.5 h), and content changes (2 × 15 min = 0.5 h). The first three months run closer to 3 h; the daily-review bonus covers the first two weeks.
  - **Platform hours**: the upkeep every client shares (monitoring, third-party API changes, dependency updates, security patches), about 6 a month in all. Clients on the platform count this one, and never fewer than 5: with fewer, the share would price the fee out of the market, and the gap is product investment.
  - **Hosting share**: the shared plan and domain ÷ the clients on them, about US$1.

An approved price below the cost loses money: report both numbers to the user.

## Third-party costs

Usage-based services bill the client directly, in accounts in its name; fixed hosting stays with the seller.

| Cost | Who pays | How to estimate it for the offer |
| --- | --- | --- |
| AI model (OpenRouter) | The client, in its own account | Expected conversations per month × cost per conversation of the configured model. OpenRouter adds 5.5 % per credit purchase (minimum US$0.80): set auto top-up of at least US$20 |
| Meta messages | The client, through its WhatsApp Business account | The assistant's replies: (conversations per month × replies per conversation − the 1,000 free a month per phone number) × Mexico's service rate. Plus utility templates per month (confirmations, reminders) × Mexico's utility rate, from the first one. Leave out conversations that start from a click-to-WhatsApp ad: Meta charges nothing in the free entry point window they open. Rates on the quote date. Until the client's own logs give replies per conversation, assume 6. Mexico's service and utility rate: US$0.0085 a message from 2026-10-01, from third-party sources until confirmed in [Meta's rate view](https://whatsappbusiness.com/es-la/products/platform-pricing/); [cuantocuestaresponder.com](https://cuantocuestaresponder.com/) (third-party, built on Meta's rate card) cross-checks the replies |
| Hosting (Cloudflare Workers Paid, US$5 a month per account) | The seller, one account shared by every client | Its share per client enters the monthly cost, not the client's costs |
| Domain | The seller | Each client runs on a subdomain of the seller's domain. A client that wants its own domain points it with a CNAME to the seller's zone (Cloudflare for SaaS custom hostname) |

Third-party costs appear in the annex with their estimate and source, and they count in the payback and the guarantee target: the client's real monthly outlay is the fee plus these costs.

Since 2026-10-01 Meta charges every reply past the free tier, counted per delivered message, not per conversation, and charges utility templates even inside the 24-hour window ([Meta's pricing](https://developers.facebook.com/docs/whatsapp/pricing)). The free tier covers replies only, never templates. Two sites on one number share one free tier. An account with no payment method stops getting its replies delivered once the free tier runs out: check the client's payment method before going live.

## Payback test

Assume the system recovers half of L:

- Monthly recovery = L × 0.5 ÷ 12 − monthly fee in MXN − third-party costs in MXN.
- Payback months = implementation in MXN ÷ monthly recovery.

**Passes** at 24 months or less. When it fails, or the recovery is zero or less, the client is a poor fit at a fair price: report it to the user with the numbers, and keep the price. Only a real leak left out of L changes the result; a bonus does not.

## Product recovery

Hours spent building the reusable product stay out of every client's price: margins recover them across clients. The script reports how many clients like this one recover them: product hours × US$45 ÷ (implementation − implementation cost). Show it to the user at the price step; it never changes the price. Ask the user for the product hours to date.

## Quick win

The smallest real result that pays the monthly fee and the third-party costs, in the client's units, from the account's numbers: "one new orthodontics patient and four avoided no-shows a month pay the fee, the AI, and Meta". When an ad campaign is in Datos, also show how many extra sales per month pay the implementation and in how many months. The return section opens with the quick win.

## Guarantee (conditional, performance-based)

| Part | Default |
| --- | --- |
| Term | 90 days from going live |
| Metric | One the system itself measures: appointments booked by the assistant, hours saved, tasks processed |
| Target | The amount that pays the monthly fee and the third-party costs by the account ((fee + third-party costs) ÷ value of one unit, rounded up) |
| Client conditions | Hand-offs answered the same day, message templates approved, business data kept current, AI credit kept with auto top-up, Meta payment method active |
| Remedy | No monthly fee until the target is met |

The implementation is never refunded.

## What the monthly fee covers

In the annex of every offer, in the client's terms.

**Covers:**

- A weekly review that the system answers well, and the fix of what it finds.
- Bugs: errors of the system, including wrong answers caused by how it is configured.
- Infrastructure monitoring: alerts and outages of the server.
- Changes in the third-party APIs it uses (Meta, the AI provider).
- Dependency updates and security patches.
- Hosting.
- Up to 2 content changes a month (prices, hours, services, message wording). A request counts as one change even when it carries several data; unused changes do not roll over.

**Response times**, in business hours: system down, the same day; a bug, 2 business days; a content change, within the week.

**Does not cover** (quoted apart):

- New features: anything the system does not do today (a new flow, an integration, another channel, a new report). They are quoted with this same rule. A change edits data or text of something that exists; a feature adds something the system does not do.
- Problems outside the system: outages of Meta or the AI provider, AI credit run out, a rejected Meta payment, a number suspended for the client's messages. The seller detects them and tells the client.
- Wrong answers caused by business data the client did not keep current.
- A new site, and training for new staff.
- The third content change of the month onward, and small out-of-scope work, at the **extra-hour rate**: loaded rate ÷ 0.7, rounded to US$5 (US$85).

## Default conditions

- Prices in USD, before tax. The invoice adds the IVA that applies; the quote shows no total with tax.
- Implementation billed at the FX of the signing date (the FX bonus can hold the quote date's).
- Monthly fee at Banxico's FIX of each month.
- 50 % of the implementation on signing, 50 % when the acceptance test passes and the system goes live.
- Acceptance test: the client's team runs real conversations and hard cases; the count and the pass criterion are written in Próximos pasos. A test not run 5 business days after delivery counts as passed.
- The monthly fee starts the month the system serves real customers, and covers the support in the annex.
- The AI provider and Meta bill the client directly, in accounts in its name; hosting is included in the monthly fee.
- The client allows its results to be used, without its name, as a case.

## Ownership and data

In the annex of every offer:

- The system's code stays the seller's. The client gets a license to use it in its business while the monthly fee is current.
- The client's third-party accounts (its WhatsApp number, Meta account, and AI account) and its data (conversations, customers, appointments) belong to the client. When the service ends, the client gets a copy of its data in CSV.

## Scarcity and deadline

- Capacity: 2 implementations per month. State it only while it is true.
- Bonus deadline: propose the quote date + 7 days. The user confirms it at the price step.
- Validity: the quote date + 15 days, so the bonus deadline falls inside it. After it, the offer is quoted again as a new version.
