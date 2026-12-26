#!/usr/bin/env python3
"""Check the public links in the GitHub project index."""
from pathlib import Path
import re
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urldefrag
from urllib.request import Request, urlopen

INDEX = Path(__file__).resolve().parents[1] / "PROJECTS.md"
MARKDOWN_LINK = re.compile(r"(?<!!)\[[^\]]+\]\((https://[^)\s]+)\)")


def resolve(url):
    request = Request(url, method="HEAD", headers={"User-Agent": "2006wu-portfolio-link-check"})
    try:
        with urlopen(request, timeout=15) as response:
            return url, str(response.status)
    except OSError as error:
        return url, str(error)


def main():
    urls = sorted({urldefrag(url).url for url in MARKDOWN_LINK.findall(INDEX.read_text())})
    if not urls:
        raise SystemExit("The project index has no HTTPS links.")
    with ThreadPoolExecutor(max_workers=4) as pool:
        results = list(pool.map(resolve, urls))
    invalid = [(url, state) for url, state in results if not state.startswith("2")]
    for url, state in invalid:
        print(f"{state}: {url}")
    print(f"{len(results) - len(invalid)}/{len(results)} links responded successfully.")
    return int(bool(invalid))


if __name__ == "__main__":
    raise SystemExit(main())
