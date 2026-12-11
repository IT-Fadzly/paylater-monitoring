# PayLater monitoring

A single-page tracker for Malaysian buy-now-pay-later accounts: **Atome**, **PayLater by Grab** and **Shopee SPayLater**.

Live page (private to the owner until shared): https://claude.ai/artifact/FWuoKd9AUvu5DN9XDsJvVe

## What it does

- **Payments** – log purchases and instalments, see what is due in the next 30 days, credit left per service, and tick off each instalment as paid (with undo). Choosing Grab defaults to 4 instalments, Atome to 3.
- **Partner shops** – one searchable directory per service. Search by shop, mall or town; filter by online / in store, category and how recently each partner was confirmed. Lists show 60 cards at a time with **Show more**.
  - **Atome · pay in 3** – 3 interest-free payments. Acceptance is **per outlet**. The list is a full copy of Atome's merchant directory: every merchant, its website and every outlet with its address. Searching a mall (e.g. "Mid Valley") shows each shop there and the matching outlets. Partners Atome has dropped stay on the list, marked in red (e.g. Brands Outlet, whose Atome page is now empty).
  - **Grab · pay in 4** – 4 monthly payments. Works at any shop with a DuitNow QR, if PayLater is available on your account; fees depend on the shop. Grab publishes no merchant directory, so the list holds every merchant named on Grab Malaysia's PayLater campaign and deals pages since 2021 (read from the pages' text, tables and merchant-logo banners), newest first.
  - **Shopee · pay in 3+** – 1, 3, 6 or 12 months. Acceptance is **per merchant**: the shop must have SPayLater enabled, not just a ShopeePay or DuitNow QR.
  - Each card shows when and where the partner was last confirmed; older ones are marked "check app".
  - **Refused here?** – save a private note (branch and date) when a shop refuses the payment method; it shows on that partner's card.
- **Vouchers** – save vouchers with code, minimum spend and expiry; see days left.

## How it is built

- `index.html` is the whole app: plain HTML, CSS and JavaScript, no build step.
- When opened as a claude.ai artifact it saves each person's data privately through the artifact `db` capability under `data/users/<id>/` (settings, purchases, vouchers and refusal notes) and falls back to `localStorage` elsewhere.
- **Atome list**: `atome.json`, a file published beside `index.html` in the artifact and loaded with `fetch()` (about 1–3 MB, too big for one db document). It is built in two steps:
  1. `scripts/crawl_atome.py OUT.json --prev OLD.json` reads Atome's sitemap, re-checks the merchants from the previous run, and follows every merchant page's "recommended merchants" links until no new merchant turns up. The sitemap alone misses live merchants (Adidas, for one). Merchants outside the directory's category lists get the category most used for their Atome sub-category. Needs network access to `www.atome.my`.
  2. `scripts/atome_page.py OUT.json atome.json` turns that into the page's format and merges the hand-checked notes in `scripts/atome_notes.json` (notes by Atome slug, plus partners Atome does not list, such as Temu's online checkout or dropped shops).
- **Grab and Shopee lists**: shared db documents `shared/grab-partners` and `shared/shopee-partners`. The page has built-in copies (`SEED`, `GSEED`, `SSEED`) used when the file or documents are unavailable, e.g. when opened locally.
- Each partner entry: `n` name, `c` category, `on` online, `st` in store, `u` source link, `w` shop website, `y` year last confirmed, `v` verification note, `o` outlets as `[name, address]`, `b` outlet names (older format), `x` note, `gone` why it is no longer a partner, `pl` plan text.
- A **daily** scheduled task ("Refresh Atome, Grab and Shopee partner lists", 10:23 MYT) reruns the Atome crawl and republishes `atome.json`, re-reads Grab's PayLater pages for new merchants and re-checks Shopee partners, then rewrites the two db documents. It needs the claude-artifacts connector to save.

## Running locally

Open `index.html` in a browser. Example data is shown until you add a purchase or press **Start fresh**; data is kept in the browser's `localStorage`, and the partner lists are the built-in copies. To see the full Atome list locally, put `atome.json` next to `index.html` and serve the folder (e.g. `python3 -m http.server`), since browsers block `fetch()` from `file://`.

Secrets (API keys) go in the cloud environment's environment variables, never in this repo.
