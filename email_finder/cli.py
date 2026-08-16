"""Command-line entry point.

Usage:
    python -m email_finder.cli --domains firma1.rs firma2.com -o results.csv
    python -m email_finder.cli --domains-file domains.txt -o results.csv --hunter
"""

import argparse
import csv
import sys

from email_finder import crawler, hunter


def read_domains_file(path: str) -> list:
    with open(path, encoding="utf-8") as f:
        return [line.strip() for line in f if line.strip() and not line.startswith("#")]


def run(domains: list, output_path: str, use_hunter: bool) -> None:
    rows = []
    for domain in domains:
        print(f"[*] Crawling {domain} ...", file=sys.stderr)
        result = crawler.crawl_domain(domain)
        for contact in result.contacts:
            rows.append(
                {
                    "domain": contact.domain,
                    "email": contact.email,
                    "type": "generic" if contact.is_generic else "personal",
                    "title_context": contact.title_context,
                    "source": contact.source_page,
                }
            )
        for err in result.errors:
            print(f"    ! {err}", file=sys.stderr)

        if use_hunter:
            try:
                for entry in hunter.domain_search(domain):
                    if not entry["email"]:
                        continue
                    name = " ".join(filter(None, [entry["first_name"], entry["last_name"]]))
                    rows.append(
                        {
                            "domain": domain,
                            "email": entry["email"],
                            "type": "personal" if name else "unknown",
                            "title_context": f"{name} - {entry['position']}".strip(" -"),
                            "source": "hunter.io",
                        }
                    )
            except hunter.HunterNotConfigured as exc:
                print(f"    ! {exc}", file=sys.stderr)

    with open(output_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["domain", "email", "type", "title_context", "source"])
        writer.writeheader()
        writer.writerows(rows)

    print(f"[*] Saved {len(rows)} contacts to {output_path}", file=sys.stderr)


def main():
    parser = argparse.ArgumentParser(description="Find public company/owner email contacts.")
    parser.add_argument("--domains", nargs="*", default=[], help="Company domains, e.g. firma.rs")
    parser.add_argument("--domains-file", help="Text file with one domain per line")
    parser.add_argument("-o", "--output", default="results.csv", help="Output CSV path")
    parser.add_argument(
        "--hunter", action="store_true",
        help="Also query Hunter.io (requires HUNTER_API_KEY env var)",
    )
    args = parser.parse_args()

    domains = list(args.domains)
    if args.domains_file:
        domains.extend(read_domains_file(args.domains_file))

    if not domains:
        parser.error("Provide at least one domain via --domains or --domains-file")

    run(domains, args.output, args.hunter)


if __name__ == "__main__":
    main()
