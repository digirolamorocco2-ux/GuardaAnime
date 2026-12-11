# GuardaAnime RC9 — Publication status

Archive integrity verified locally: 178 files, 81.14 MB. The complete archive is available in the conversation as `GuardaAnime_3.0_RC9_Professional_Discovery.zip`.

Repository: https://github.com/digirolamorocco2-ux/GuardaAnime (public), branch `main`.

## GitHub state
The repository currently contains documentation and the cumulative Master, but NOT the 178 source/archive files. This was rechecked against the recursive Git tree.

A guarded manual Cloudflare deployment workflow has been added:
`.github/workflows/deploy-cloudflare.yml`
Commit: `15d741eaa05393ff0c8a430fd899932061e308d8`.

The workflow requires:
- GitHub Actions secret `CLOUDFLARE_API_TOKEN` with Workers deployment permission.
- The complete project tree on `main` (it checks for `wrangler.toml`, `worker.mjs`, `public/index.html`, and `public/catalog-2026-27.json.gz`).
- Manual workflow dispatch with confirmation string `DEPLOY`.

The secret value cannot be read or verified through the GitHub integration. No workflow run or Cloudflare deployment has been triggered.

## Verification notes
- RC9 ZIP: 178 files, 81.14 MB; SHA-256 from the earlier verified archive report: `4235be10326d90d5ab97b6de73333ff36e07ebe93ff926e38548c010d6d72e9b`.
- Node syntax checks passed for core JavaScript modules.
- Chromium mobile search/detail smoke test passed.
- Isolated Dragon Ball search test found 64 matching catalog records and opened a detail page.
- Full live video playback, persistence suite, release suite and live Cloudflare routes are not certified.

## Remaining blockers
The GitHub integration in this session can create and update UTF-8 text files and Git objects, but does not expose a local binary/archive upload path. Therefore it cannot transfer the 178-file ZIP from the conversation filesystem to GitHub directly. The Cloudflare secret is write-only and cannot be inspected. The manual workflow is ready but will fail its source-file checks until the full project is imported.

No Cloudflare deployment has occurred. No site publication is claimed. No spending occurred.
