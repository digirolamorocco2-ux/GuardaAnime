CREATE TABLE IF NOT EXISTS catalog_release (
  id TEXT PRIMARY KEY,
  filename TEXT NOT NULL,
  row_count INTEGER NOT NULL CHECK (row_count > 0),
  sha256 TEXT NOT NULL CHECK (length(sha256) = 64)
);
INSERT OR IGNORE INTO catalog_release VALUES ('2026-27','catalog-2026-27.json.gz',41537,'948a3c5ca70e4c0c2b088552d5130656317bf4dfb67a9ec0b6e0d641c9f4075d');
