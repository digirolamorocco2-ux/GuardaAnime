# GuardaAnime RC9 — Publication status

Repository: https://github.com/digirolamorocco2-ux/GuardaAnime (public), branch `main`.

## RC9 archive verified in this session
- ZIP: 178 files, 81.14 MB.
- SHA-256: `c6bbcbc47bf37ad0eb197cdea9d7f1a1383ece879f0005498d4019ba405bd878`.
- Required deployment files present in archive: `wrangler.toml`, `worker.mjs`, `public/index.html`, `public/catalog-2026-27.json.gz`.
- Node syntax checks passed for `worker.mjs`, `anime-pages.mjs`, `one-piece.mjs`, `functions/api/catalog.js`.
- `tests/test_mobile.py` rerun from extracted archive: PASS.

## GitHub state
The current recursive Git tree contains project documentation and workflow configuration only. It does NOT contain the complete 178-file application source tree or catalog. The binary archive is not present in the repository.

A guarded manual Cloudflare deployment workflow is active and updated to accept either an extracted source tree or the complete RC9 ZIP placed at repository root:
`.github/workflows/deploy-cloudflare.yml`
Workflow ID: `450461328`
Initial workflow commit: `15d741eaa05393ff0c8a430fd899932061e308d8`. Latest workflow update: `ed16c9283fc2f14923d072b225d04962d2677c38`.

The workflow checks for the four required source files, resolves the Cloudflare account using the secret `CLOUDFLARE_API_TOKEN`, and deploys with Wrangler only after manual dispatch confirmation `DEPLOY`.

## Not completed
- The connected GitHub integration does not expose a binary upload/local filesystem transfer operation for the 178-file archive.
- GitHub Actions secret values are write-only and cannot be inspected; presence and validity of `CLOUDFLARE_API_TOKEN` are not verified here.
- No workflow run has been dispatched.
- No Cloudflare Worker deployment has been executed.
- No live website URL or live video playback has been verified.

Therefore GuardaAnime RC9 is prepared and locally smoke-tested, but the complete source is not yet on GitHub and the website is NOT published. No spending occurred.
