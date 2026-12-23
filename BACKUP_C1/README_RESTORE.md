# Castle Universe — Backup C1 (2026-12-23)

- Repository: `digirolamorocco2-ux/GuardaAnime`
- Backup branch: `backup/c1-2026-12-23`
- Source snapshot: `main` @ `0f74d94f2c7f67240478100b017a9aa7450e15bb`
- Source tree digest (sha256 of sorted path/type/sha list): `dbfded0c7b60ca8bc253e610f9559879128013a8c93d74c280e0c1c14872d127`
- Tracked entries at snapshot: 1168
- Generated: 2026-12-23T20:25:13Z by OpenHands (backup C1)

## Restore
```bash
git clone https://github.com/digirolamorocco2-ux/GuardaAnime.git
cd GuardaAnime
git checkout 0f74d94f2c7f67240478100b017a9aa7450e15bb                 # exact source snapshot
# or include this backup folder:
git checkout backup/c1-2026-12-23
git rev-parse HEAD                  # must be 0f74d94f2c7f67240478100b017a9aa7450e15bb on the source checkout
```
For private repos use your authorized GitHub credentials. Do not store tokens in files.

## Verify
- `BACKUP_C1/BACKUP_MANIFEST.json` contains commit, tree, digest, counts and added files.
- `BACKUP_C1/SHA256SUMS_BACKUP_C1.txt` covers the files added by this backup.
- On the source checkout, `git rev-parse HEAD` must equal the commit above.

## Scope
This branch does not modify `main` or any production branch. It adds documentation
and (where noted) recovered authentic sources that were missing from the repository.
No passwords, tokens, API keys, keystores or signing certificates are included.
