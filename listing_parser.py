"""Extract supported Schema.org business records from local HTML, without network access."""
from __future__ import annotations

import argparse
from html.parser import HTMLParser
import json
from pathlib import Path
import sys
from typing import Iterator
from urllib.parse import urlsplit

MAX_BYTES = 8 * 1024 * 1024
BUSINESS_TYPES = frozenset({
    'LocalBusiness', 'Restaurant', 'CafeOrCoffeeShop', 'Bakery', 'Store',
    'GroceryStore', 'HardwareStore', 'AutoRepair', 'Plumber', 'Electrician',
    'Dentist', 'HairSalon', 'Hotel', 'RealEstateAgent', 'ProfessionalService',
})
ADDRESS_FIELDS = {
    'street': 'streetAddress', 'city': 'addressLocality',
    'region': 'addressRegion', 'postal_code': 'postalCode', 'country': 'addressCountry',
}


class JSONLDScripts(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=False)
        self.scripts: list[str] = []
        self._parts: list[str] | None = None

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        kind = (dict(attrs).get('type') or '').split(';', 1)[0].strip().lower()
        if tag == 'script' and kind == 'application/ld+json':
            self._parts = []

    def handle_data(self, data: str) -> None:
        if self._parts is not None:
            self._parts.append(data)

    def handle_endtag(self, tag: str) -> None:
        if tag == 'script' and self._parts is not None:
            self.scripts.append(''.join(self._parts))
            self._parts = None


def business_types(value: object) -> list[str]:
    items = value if isinstance(value, list) else [value]
    out = []
    for item in items:
        if not isinstance(item, str):
            continue
        kind = item.strip()
        for prefix in ('https://schema.org/', 'http://schema.org/', 'schema:'):
            if kind.startswith(prefix):
                kind = kind[len(prefix):]
                break
        if kind in BUSINESS_TYPES and kind not in out:
            out.append(kind)
    return out


def nodes(value: object) -> Iterator[dict]:
    """Visit top-level objects/lists and JSON-LD graph containers, not arbitrary child fields."""
    stack = [value]
    while stack:
        item = stack.pop()
        if isinstance(item, list):
            stack.extend(reversed(item))
        elif isinstance(item, dict):
            yield item
            graph = item.get('@graph')
            if isinstance(graph, (dict, list)):
                stack.append(graph)


def text(value: object) -> str | None:
    if isinstance(value, str) and value.strip():
        return value.strip()
    return None


def website(value: object) -> str | None:
    candidate = text(value)
    if candidate is None or any(ch.isspace() for ch in candidate):
        return None
    try:
        parts = urlsplit(candidate)
        if parts.scheme in ('http', 'https') and parts.hostname and parts.username is None:
            return candidate
    except ValueError:
        pass
    return None


def extract(page: str) -> tuple[list[dict], int]:
    """Return normalized business records and number of skipped malformed JSON-LD blocks."""
    parser = JSONLDScripts()
    parser.feed(page)
    parser.close()
    records = []
    malformed = 0
    ids: set[str] = set()
    for script in parser.scripts:
        try:
            data = json.loads(script)
        except (ValueError, RecursionError):
            malformed += 1
            continue
        for item in nodes(data):
            types, name = business_types(item.get('@type')), text(item.get('name'))
            if not types or not name:
                continue
            identity = text(item.get('@id'))
            if identity and identity in ids:
                continue
            raw_address = item.get('address')
            address = raw_address if isinstance(raw_address, dict) else {}
            record = {
                'name': name,
                'types': types,
                'id': identity,
                'address': {field: text(address.get(key)) for field, key in ADDRESS_FIELDS.items()},
                'website': website(item.get('url')),
            }
            records.append(record)
            if identity:
                ids.add(identity)
    return records, malformed


def main(argv: list[str] | None = None) -> int:
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('html_file', type=Path, help='A local UTF-8 HTML file you have permission to use')
    args = cli.parse_args(argv)
    try:
        with args.html_file.open('rb') as source:
            data = source.read(MAX_BYTES + 1)
        if len(data) > MAX_BYTES:
            cli.error('HTML file exceeds 8 MiB')
        records, malformed = extract(data.decode('utf-8-sig'))
    except (OSError, UnicodeError) as error:
        cli.error(str(error))
    if malformed:
        print(f'Skipped {malformed} malformed JSON-LD block(s).', file=sys.stderr)
    print(json.dumps(records, ensure_ascii=True, indent=2))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
