# PayLater monitoring

A single-page tracker for Malaysian buy-now-pay-later accounts: **Atome**, **PayLater by Grab** and **Shopee SPayLater**.

Live page (private to the owner until shared): https://claude.ai/artifact/FWuoKd9AUvu5DN9XDsJvVe

## What it does

- **Payments** – log purchases and instalments, see what is due in the next 30 days, credit left per service, and tick off each instalment as paid (with undo).
- **Partner shops** – searchable directories of
  - Atome partners (pay in 3, interest-free), online and in store
  - PayLater by Grab partners (pay in 4 monthly; works at any DuitNow QR shop)
  - Shopee SPayLater in-store partners
- **Vouchers** – save vouchers with code, minimum spend and expiry; see days left.

## How it is built

- `index.html` is the whole app: plain HTML, CSS and JavaScript, no build step.
- When opened as a claude.ai artifact it saves each person's data privately through the artifact `db` capability (`data/users/<id>/…`) and falls back to `localStorage` elsewhere.
- Partner lists come from shared db documents `shared/atome-partners` and `shared/grab-partners`; the page has a built-in copy (`SEED`, `GSEED`) used when those are unavailable.
- A weekly scheduled task ("Refresh Atome and Grab partner lists", Mondays 10:23 MYT) researches partner changes and rewrites those two db documents.

## Running locally

Open `index.html` in a browser. Example data is shown until you add a purchase or press **Start fresh**; data is kept in the browser's `localStorage`.

Secrets (API keys) go in the cloud environment's environment variables, never in this repo.
