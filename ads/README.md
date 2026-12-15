# SimoesCTT static ads — house ads + direct sponsorship

Self-served ads for **F-Droid builds only**. Paid builds (Stripe / itch /
Huawei / RuStore) carry no ads and no ad code. **No AdMob, no proprietary
ad/tracking SDK, no advertising ID, no per-user tracking** — F-Droid bans
proprietary ad SDKs; this system is a static JSON file plus PNG creatives
on GitHub Pages, with a bundled fallback in the APK for offline apps.

## Live URLs

- Feed: https://simoesctt.github.io/packages/ads.json
- Sponsorship sales page: https://simoesctt.github.io/packages/ads/
- Creatives: https://simoesctt.github.io/packages/ads/android-bundle.png
  (also `everything-bundle.png`, `server-audit.png`, `sponsor-slot.png`)

Local source mirrors the repo layout: `~/workspace/ads/site/ads.json` +
`~/workspace/ads/site/ads/` → `SimoesCTT/packages` repo root `ads.json` +
`ads/`. Publishing only **adds** these files; the existing dnf/zypper/DEB
package site is untouched.

## House ads in the feed (2026-12-16)

| Slot | Offer | Link ref |
|---|---|---|
| `house-android-bundle` | Android Bundle $29.99 | `?ref=fdroid-android-bundle` |
| `house-everything-bundle` | Everything Bundle $79.99 | `?ref=fdroid-everything-bundle` |
| `house-server-audit` | Linux Server Audit S$499 | `?ref=fdroid-server-audit` |
| `sponsor-slot-open` | Your ad here S$50/mo | `?ref=fdroid-sponsor` |

Stripe links are the live Singapore-account links from the SimoesCTT store
list. Sponsor-slot rate card: single app S$50/mo, all eligible apps
S$120/mo, all apps 3 months S$300 — see the sales page.

## ads.json schema

```json
{
  "version": 1,
  "updated": "2026-12-16",
  "publisher": "SimoesCTT",
  "policy": {"sdk": "none", "tracking": "none", "advertising_id": "none"},
  "slots": [{
    "id": "house-android-bundle",
    "type": "house | sponsor-slot | sponsor",
    "sponsor": "SimoesCTT",
    "headline": "≤40 chars",
    "body": "≤90 chars",
    "image": "https://simoesctt.github.io/packages/ads/android-bundle.png",
    "url": "https://…?ref=fdroid-…",
    "starts": null,
    "ends": null,
    "weight": 3,
    "active": true,
    "placement": ["banner", "card"],
    "dismissible": true
  }]
}
```

Client rules (F-Droid flavor only):

- Pick among `active` slots whose `starts`/`ends` window (null = evergreen)
  includes today, weighted by `weight`; max 3 sponsors + house in rotation.
- One small banner/home card, dismissible per session. No animation, no
  interstitial in tools, no sound. App stays fully functional.
- Offline-first: bundle this JSON + creatives in the APK; refresh from the
  URL only in apps that already declare INTERNET. Never add INTERNET
  permission just for ads (Freedom/Recorder keep no-INTERNET trust).
- Phase trio / MedPhase / NS Solver: About-page card only, house/donate
  first. Sponsor banners only in Freedom / Mars Clock / Recorder.
- Declare `AntiFeatures: Ads` in fdroiddata + description disclosure.

## Adding a sponsor

1. Americo approves the sponsor (no crypto/gambling/adult/medical claims,
   HTTPS landing page, no tracking SDK on the link).
2. Stripe payment link/invoice on the Singapore account (create products
   only when a sponsor agrees — no dead links).
3. Add/replace a slot in `ads.json` with `type: "sponsor"`, real
   `starts`/`ends` dates, creative PNG 512×256 under `ads/`, and the
   sponsor's own UTM/ref link. Validate, commit, confirm live dates by email.

## Creatives

512×256 PNGs generated locally with Python PIL — no external assets:

```bash
python3 ads/generate_banners.py   # rewrites the 4 PNGs next to the script
python3 -m json.tool ads.json     # validate the feed
```
