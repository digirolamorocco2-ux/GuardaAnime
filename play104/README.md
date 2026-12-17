# Play104 — handoff for Claude and other agents

Start here on branch `staging/film-serie-tv-play104`.

1. Read `play104/MASTER_CUMULATIVO_C2.txt` (includes earlier project context) and `play104/play104-mobile.css`.
2. The CSS is a **candidate only**, not integrated into the production bundle. The existing deploy pipeline remains unchanged.
3. Reproduce the user's mobile screenshot issue on 360/393 px: oversized header/search, image and title separated, title too large, and possible layout shifts during load. Check the real DOM and style precedence before modifying the installer.
4. Match the visual identity of the actual `digirolamorocco.com` homepage. Reuse existing Castle House tokens and `play93/castle-mark.svg` where suitable; don't invent a logo without inspecting the portal.
5. Run `python3 play104/test_play104.py` (structural checks only), then actual browser/mobile tests, desktop regressions, accessibility, theme persistence, player and CLS measurements.
6. Save validated changes and updated master on this staging branch only after authorization; no merge to main, GitHub workflow dispatch, Cloudflare deploy, or paid service without explicit approval.

Base commit at branch creation: `71786fd07e2e8ccfe3ff55053da3adcdbaada7a4`.
