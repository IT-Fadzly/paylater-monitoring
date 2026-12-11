# PayLater monitoring

A single-page tracker for Malaysian buy-now-pay-later accounts: **Atome**, **PayLater by Grab** and **Shopee SPayLater**.

Live page (private to the owner until shared): https://claude.ai/artifact/FWuoKd9AUvu5DN9XDsJvVe

## What it does

- **Payments** – log purchases and instalments, see what is due in the next 30 days, credit left per service, and tick off each instalment as paid (with undo). Choosing Grab defaults to 4 instalments, Atome to 3.
- **Partner shops** – one searchable directory per service, filterable by online / in store, category and how recently each partner was confirmed:
  - **Atome · pay in 3** – 3 interest-free payments. Acceptance is **per outlet**: cards link to Atome's outlet list for that shop and show the listed outlets where known (e.g. Brands Outlet: Fahrenheit 88, Melawati Mall, Sunway Putra Mall).
  - **Grab · pay in 4** – 4 monthly payments. Works at any shop with a DuitNow QR, if PayLater is available on your account; fees depend on the shop.
  - **Shopee · pay in 3+** – 1, 3, 6 or 12 months. Acceptance is **per merchant**: the shop must have SPayLater enabled, not just a ShopeePay or DuitNow QR.
  - Each card shows when and where the partner was last confirmed; older ones are marked "check app".
  - **Refused here?** – save a private note (branch and date) when a shop refuses the payment method; it shows on that partner's card.
- **Vouchers** – save vouchers with code, minimum spend and expiry; see days left.

## How it is built

- `index.html` is the whole app: plain HTML, CSS and JavaScript, no build step.
- When opened as a claude.ai artifact it saves each person's data privately through the artifact `db` capability under `data/users/<id>/` (settings, purchases, vouchers and refusal notes) and falls back to `localStorage` elsewhere.
- Partner lists come from three shared db documents: `shared/atome-partners`, `shared/grab-partners` and `shared/shopee-partners`. The page has built-in copies (`SEED`, `GSEED`, `SSEED`) used when those are unavailable, e.g. when opened locally.
- Each partner entry: `n` name, `c` category, `on` online, `st` in store, `u` source link, `y` year last confirmed, `v` verification note, `b` listed outlets, `x` note, `pl` plan text.
- A weekly scheduled task ("Refresh Atome, Grab and Shopee partner lists", Mondays 10:23 MYT) re-checks every partner at outlet/merchant level, adds newly found partners with a source, and rewrites the three db documents. It needs the claude-artifacts connector to save.

## Running locally

Open `index.html` in a browser. Example data is shown until you add a purchase or press **Start fresh**; data is kept in the browser's `localStorage`, and the partner lists are the built-in copies.

Secrets (API keys) go in the cloud environment's environment variables, never in this repo.
