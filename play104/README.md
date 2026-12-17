# Play104 — handoff for Claude and other agents

Start here on branch `staging/film-serie-tv-play104`.

1. Read `play104/MASTER_CUMULATIVO_C2.txt` (includes earlier project context) and `play104/play104-mobile.css`.
2. The CSS is a **candidate only**, not integrated into the production bundle. The existing deploy pipeline remains unchanged.
3. Reproduce the user's mobile screenshot issue on 360/393 px: oversized header/search, image and title separated, title too large, and possible layout shifts during load. Check the real DOM and style precedence before modifying the installer.
4. Match the visual identity of the actual `digirolamorocco.com` homepage. Reuse existing Castle House tokens and `play93/castle-mark.svg` where suitable; don't invent a logo without inspecting the portal.
5. Run `python3 play104/test_play104.py` (structural checks only), then actual browser/mobile tests, desktop regressions, accessibility, theme persistence, player and CLS measurements.
6. Save validated changes and updated master on this staging branch only after authorization; no merge to main, GitHub workflow dispatch, Cloudflare deploy, or paid service without explicit approval.

Base commit at branch creation: `71786fd07e2e8ccfe3ff55053da3adcdbaada7a4`.

## Confirmed visual reference and functional requirements — C3
User provided screenshot of https://digirolamorocco.com/ on Android (17 Dec 2026 16:57): warm cream backgrounds, dark petrol-green text/buttons, restrained orange spiral logo, serif editorial headlines, compact circular search/menu icons, pill search bar, generous but orderly spacing. This screenshot is the authoritative visual direction, not a license to copy brand assets blindly.
**Mandatory:** a clearly visible, keyboard-accessible link from Film e Serie TV to https://digirolamorocco.com/ (works on mobile and desktop, no redirect loops); verify actual click/navigation. **Login must work**: discover the actual existing auth architecture, confirm supported login, logout, session persistence, errors, mobile behavior and origin/cookie constraints. Do NOT assert shared SSO or add insecure cross-domain cookies without verification. If no backend login is available, mark blocked and report evidence rather than showing a fake button.
**Visual:** coordinate film branding with portal spiral logo using an authorized existing asset or original variant, preserving accessible name and sharp SVG/raster sizes. Fix first-render CLS, oversized header/search, banner split, huge title; test 360/393 px and desktop.
Do not claim these requirements implemented: this update only records the user-approved target. No main/production changes.

## C4 implemented by ChatGPT (before Claude)
- Actual staging reconstruction now calls `play104/install.py` from `scripts/apply-play92-97.sh` after Play103 and before CSP99.
- Installer adds the responsive CSS layer to `DESIGN93` and an accessible static link back to `https://digirolamorocco.com/` in `public/index.html`.
- **Not tested on reconstructed RC12 or Android browser**; run staging QA before any LIVE. The login/backend integration remains **unverified and unimplemented**, not a fake success. No new logo asset was created.
- Read `play104/MASTER_CUMULATIVO_C4.txt` for current authoritative state, not C2.

## C15 — GitHub-first continuity (mandatory)
The authoritative cumulative Master is now `play104/MASTER_CUMULATIVO_C15.txt`. Every future cycle must save new source, tests, and an append-only cumulative Master on this staging branch. Never rely on chat-only artifacts for continuity. RC12 ZIP absence is a recorded blocker; do not retry identical searches without new evidence. No LIVE until three complete browser-validated updates.
