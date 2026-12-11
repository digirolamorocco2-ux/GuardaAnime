"""Generate the regular-episode index from the TVmaze One Piece (1999) JSON."""
import json
from pathlib import Path
import sys

source = json.loads(Path(sys.argv[1]).read_text())
assert len(source) >= 1 and len({row['id'] for row in source}) == len(source)
assert all(row['type'] == 'regular' for row in source)
episodes = sorted(source, key=lambda row: (row['season'], row['number']))
snapshot = {
    'source': 'https://www.tvmaze.com/shows/1505/one-piece/episodes',
    'license': 'CC BY-SA',
    'episodes': [
        {'number': number, 'season': episode['season'], 'title': episode['name'],
         'date': episode.get('airdate') or None, 'source': episode['url']}
        for number, episode in enumerate(episodes, 1)
    ]
}
root=Path(__file__).resolve().parents[1]
(root/'public/data/one-piece-episodes.json').write_text(
    json.dumps(snapshot, ensure_ascii=False, separators=(',',':'))+'\n', encoding='utf-8')
print(f"{len(episodes)} episodi, {episodes[0]['season']}–{episodes[-1]['season']}")
