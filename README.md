# YellowPages listing parser

A small offline example for extracting business names, basic address fields and website URLs from Schema.org business markup in a local HTML file. It is a clean implementation, not the production YellowPages Scraper extension or service. It is not affiliated with Yellow Pages or any directory operator.

## Try the synthetic example

Use Python 3.10 or newer. There are no third-party packages to install.

```sh
python3 listing_parser.py synthetic-listing.html
python3 -m unittest -v test_parser
```

The included synthetic-listing.html is invented. Its URLs use the reserved `example.test` domain. To try a file you have permission to process:

```sh
python3 listing_parser.py /path/to/local-listing.html > listings.json
```

A page with no supported records returns `[]`. Invalid JSON-LD blocks are skipped with a warning on standard error. Files over 8 MiB, missing files, and inputs that cannot be decoded as UTF-8 are rejected. See the [data dictionary](DATA_DICTIONARY.md) for field definitions and limitations.

## Scope and permission

The script reads a local file you give it. It does not open websites, collect data from a live directory, follow links, run JavaScript, use accounts or reproduce anyone's private scraping logic. It only recognizes a small set of Schema.org business types inside JSON-LD. It will not parse pages that lack that markup, and we have not tested it against any live directory. It does not validate that the listing is accurate, current or safe to redistribute. Only use files you have permission to process, and check applicable terms before publishing any resulting data.

Our separate product and its documentation are at [YellowPages Scraper](https://yellowpages-scraper.com/). This repository does not include its source code, production data or credentials.

MIT licensed. See [LICENSE](LICENSE).
