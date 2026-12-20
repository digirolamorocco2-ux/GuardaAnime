"""Add addressable anchors to the existing Play113 facades; no other DOM edits."""
import re
from html.parser import HTMLParser

class _Cards(HTMLParser):
    def __init__(self, source):
        super().__init__(convert_charrefs=False)
        self.starts = [0] + [m.end() for m in re.finditer(r'\n', source)]
        self.article = None
        self.found = {}
        self.ids = set()

    def handle_starttag(self, tag, attrs):
        attr = dict(attrs)
        cls = attr.get('class', '').split()
        if 'id' in attr:
            self.ids.add(attr['id'])
        if tag == 'article' and 'play113Card' in cls:
            line, col = self.getpos()
            self.article = (self.starts[line-1] + col + len('<article'), attr.get('id'))
        if tag == 'button' and 'play113Play' in cls:
            ident = attr.get('data-id')
            if not self.article or not ident or ident in self.found:
                raise ValueError('Play113 anchor cannot be resolved')
            self.found[ident] = (self.article, attr.get('data-kind'))

    def handle_endtag(self, tag):
        if tag == 'article':
            self.article = None

def add_anchors(text, items):
    parser = _Cards(text)
    parser.feed(text)
    parser.close()
    if set(parser.found) != {item['id'] for item in items}:
        raise ValueError('Play113 facades and featured source IDs differ')
    inserts = []
    for item in items:
        ident = item['id']
        if not re.fullmatch(r'[A-Za-z0-9_-]+', ident):
            raise ValueError('Unexpected source ID')
        (pos, old), kind = parser.found[ident]
        anchor = 'p123-' + ident
        if kind != item['kind'] or old not in (None,anchor):
            raise ValueError('Play113 article has changed')
        if not old:
            if anchor in parser.ids:
                raise ValueError('Play113 anchor is already in use')
            inserts.append((pos, f' id="{anchor}" tabindex="-1"'))
    for pos, attr in sorted(inserts, reverse=True):
        text = text[:pos] + attr + text[pos:]
    return text
