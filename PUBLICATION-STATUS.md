# GuardaAnime RC9 — Publication status

Archive integrity verified locally: 178 files, 81.14 MB. Updated ZIP SHA-256: `c6bbcbc47bf37ad0eb197cdea9d7f1a1383ece879f0005498d4019ba405bd878`.

Node syntax checks passed for worker.mjs, anime-pages.mjs, one-piece.mjs and functions/api/catalog.js.

Chromium checks passed:
- tests/test_mobile.py
- tests/test_stream_local.py
- tests/test_rc9_professional.py after correcting its ambiguous selector to the exact “Cerca” button: 6 suggestions, 6 results, dedicated detail page and zero JS errors.
- Isolated Dragon Ball catalog test: 64 matching records, search and detail opening.

Not yet passed/verified:
- tests/test_anime_pages.py requires Worker routes such as /sitemap.xml; static serving returned 404.
- test_collections.py, test_persistence.py, test_local_video.py and test_release.py were blocked by the browser environment on localhost/file URLs.
- test_import.py has an obsolete expectation of 75 records.
- No live remote video playback certification.

Repository is public: https://github.com/digirolamorocco2-ux/GuardaAnime

The full 178-file archive is NOT imported into the repository. The available GitHub connector can commit UTF-8 text files but cannot transfer this local binary archive. No Cloudflare deployment was performed because no authorized Cloudflare deployment connection/credentials are available in this session. Thus the public repository documentation is updated, but the live site is NOT published.

No spending occurred.