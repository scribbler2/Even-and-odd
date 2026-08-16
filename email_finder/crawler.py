"""Crawls a company's public website for contact emails and named contacts
(owner/manager) mentioned near their title on the page.

Only visits pages the site itself publishes (homepage + common contact-style
paths) and respects robots.txt. Does not touch LinkedIn or any third-party
platform.
"""

import re
import time
import urllib.parse
import urllib.robotparser
from dataclasses import dataclass, field

import requests
from bs4 import BeautifulSoup

USER_AGENT = "Mozilla/5.0 (compatible; EmailContactFinder/1.0)"
REQUEST_TIMEOUT = 10
CRAWL_DELAY_SECONDS = 1.0

CANDIDATE_PATHS = [
    "",
    "/contact",
    "/contact-us",
    "/kontakt",
    "/o-nama",
    "/about",
    "/about-us",
    "/team",
    "/tim",
    "/impressum",
    "/management",
    "/menadzment",
]

EMAIL_RE = re.compile(r"[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}")

TITLE_KEYWORDS = [
    "direktor", "vlasnik", "osnivac", "osnivač", "izvrsni direktor",
    "izvršni direktor", "ceo", "owner", "founder", "manager", "menadzer",
    "menadžer", "predsednik",
]

GENERIC_LOCAL_PARTS = {
    "info", "contact", "office", "kontakt", "sales", "support", "hello",
    "mail", "admin", "webmaster", "marketing",
}


@dataclass
class Contact:
    domain: str
    email: str
    is_generic: bool
    title_context: str = ""
    source_page: str = ""


@dataclass
class CrawlResult:
    domain: str
    contacts: list = field(default_factory=list)
    pages_visited: list = field(default_factory=list)
    errors: list = field(default_factory=list)


def _is_generic(email: str) -> bool:
    local = email.split("@", 1)[0].lower()
    return local in GENERIC_LOCAL_PARTS


def _allowed_by_robots(base_url: str, path: str) -> bool:
    rp = urllib.robotparser.RobotFileParser()
    rp.set_url(urllib.parse.urljoin(base_url, "/robots.txt"))
    try:
        rp.read()
    except Exception:
        return True
    return rp.can_fetch(USER_AGENT, urllib.parse.urljoin(base_url, path))


def _extract_title_context(soup: BeautifulSoup, email: str) -> str:
    text = soup.get_text(separator="\n")
    lines = [line.strip() for line in text.split("\n") if line.strip()]
    email_line_idx = next((i for i, line in enumerate(lines) if email in line), None)
    if email_line_idx is None:
        return ""
    window = lines[max(0, email_line_idx - 3): email_line_idx + 1]
    for line in window:
        lowered = line.lower()
        if any(keyword in lowered for keyword in TITLE_KEYWORDS):
            return line
    return ""


def crawl_domain(domain: str, delay: float = CRAWL_DELAY_SECONDS) -> CrawlResult:
    domain = domain.strip()
    if not domain.startswith(("http://", "https://")):
        base_url = f"https://{domain}"
    else:
        base_url = domain
        domain = urllib.parse.urlparse(domain).netloc

    result = CrawlResult(domain=domain)
    session = requests.Session()
    session.headers.update({"User-Agent": USER_AGENT})

    seen_emails = set()
    for path in CANDIDATE_PATHS:
        url = urllib.parse.urljoin(base_url, path)
        if not _allowed_by_robots(base_url, path):
            result.errors.append(f"{url}: disallowed by robots.txt")
            continue
        try:
            response = session.get(url, timeout=REQUEST_TIMEOUT)
        except requests.RequestException as exc:
            result.errors.append(f"{url}: {exc}")
            continue
        finally:
            time.sleep(delay)

        if response.status_code != 200:
            continue

        result.pages_visited.append(url)
        soup = BeautifulSoup(response.text, "html.parser")

        for match in EMAIL_RE.findall(response.text):
            email = match.lower()
            if email in seen_emails:
                continue
            seen_emails.add(email)
            result.contacts.append(
                Contact(
                    domain=domain,
                    email=email,
                    is_generic=_is_generic(email),
                    title_context=_extract_title_context(soup, match),
                    source_page=url,
                )
            )

    return result
