from __future__ import annotations

import argparse
import json
import re
import time
from collections import Counter, deque
from pathlib import Path
from typing import Any
from urllib.parse import parse_qsl, urlencode, urljoin, urlparse, urlunparse

import requests
from bs4 import BeautifulSoup


DEFAULT_START_URL = "https://mbc.uz/uz"
DEFAULT_OUT_DIR = Path("mbc_scraper/output")
DEFAULT_MAX_PAGES = 40
DEFAULT_DELAY_SECONDS = 0.25
USER_AGENT = "Mozilla/5.0 (compatible; SoyBoyiMbcScraper/1.0; +https://mbc.uz/uz)"

SKIP_EXTENSIONS = {
    ".jpg",
    ".jpeg",
    ".png",
    ".gif",
    ".svg",
    ".webp",
    ".pdf",
    ".doc",
    ".docx",
    ".xls",
    ".xlsx",
    ".zip",
    ".rar",
    ".mp4",
    ".mp3",
    ".avi",
    ".mov",
    ".webm",
    ".ico",
}

PHONE_RE = re.compile(r"\+?\d[\d\s()\-]{7,}\d")
EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
SOCIAL_HOSTS = {
    "facebook.com": "facebook",
    "instagram.com": "instagram",
    "telegram.me": "telegram",
    "t.me": "telegram",
    "youtube.com": "youtube",
    "linkedin.com": "linkedin",
}
PROJECT_NAME_RE = re.compile(r"^[A-Z0-9' -]{2,}$")


def normalize_whitespace(value: str) -> str:
    return " ".join(value.split()).strip()


def dedupe_preserve_order(values: list[str]) -> list[str]:
    seen: set[str] = set()
    output: list[str] = []
    for value in values:
        if value and value not in seen:
            seen.add(value)
            output.append(value)
    return output


def canonicalize_url(url: str) -> str:
    parsed = urlparse(url)
    scheme = parsed.scheme or "https"
    netloc = parsed.netloc.lower()
    path = parsed.path or "/"
    if path != "/" and path.endswith("/"):
        path = path.rstrip("/")
    query_items = [(key, value) for key, value in parse_qsl(parsed.query, keep_blank_values=True) if not key.startswith("utm_")]
    query = urlencode(sorted(query_items))
    return urlunparse((scheme, netloc, path, "", query, ""))


def derive_main_host_prefix(start_url: str) -> str:
    parsed = urlparse(start_url)
    if parsed.netloc.lower() != "mbc.uz":
        return ""
    parts = [part for part in parsed.path.split("/") if part]
    if not parts:
        return ""
    return f"/{parts[0]}"


def is_allowed_url(url: str, main_host_prefix: str = "") -> bool:
    parsed = urlparse(url)
    if parsed.scheme not in {"http", "https"}:
        return False
    host = parsed.netloc.lower()
    if host != "mbc.uz" and not host.endswith(".mbc.uz"):
        return False
    if host == "mbc.uz" and main_host_prefix:
        normalized_prefix = main_host_prefix.rstrip("/")
        normalized_path = (parsed.path or "/").rstrip("/") or "/"
        if normalized_path != normalized_prefix and not normalized_path.startswith(f"{normalized_prefix}/"):
            return False
    path = parsed.path.lower()
    return not any(path.endswith(ext) for ext in SKIP_EXTENSIONS)


def classify_page(url: str) -> str:
    parsed = urlparse(url)
    path = parsed.path.lower()
    host = parsed.netloc.lower()
    if host != "mbc.uz":
        return "subdomain_page"
    if path in {"/", "/uz", "/uz/"}:
        return "home"
    if path.endswith("/projects"):
        return "projects_index"
    if "/projects/" in path or "/project/" in path:
        return "project_detail"
    if path.endswith("/about"):
        return "about"
    if path.endswith("/news"):
        return "news_index"
    if "/news/" in path:
        return "news_detail"
    if path.endswith("/appeal"):
        return "appeal"
    return "other"


def fetch_html(session: requests.Session, url: str, timeout: int) -> tuple[str | None, str | None]:
    try:
        response = session.get(url, timeout=timeout)
        response.raise_for_status()
    except requests.RequestException as exc:
        return None, str(exc)

    content_type = response.headers.get("Content-Type", "")
    if "text/html" not in content_type:
        return None, f"Skipped non-HTML content type: {content_type}"
    return response.text, None


def clean_soup(soup: BeautifulSoup) -> None:
    for tag in soup(["script", "style", "noscript", "template", "svg"]):
        tag.decompose()


def extract_headings(soup: BeautifulSoup) -> list[str]:
    headings = [normalize_whitespace(tag.get_text(" ", strip=True)) for tag in soup.find_all(["h1", "h2", "h3", "h4"])]
    return dedupe_preserve_order([heading for heading in headings if heading])


def extract_paragraphs(soup: BeautifulSoup) -> list[str]:
    paragraphs: list[str] = []
    for tag in soup.find_all(["p", "li", "dd"]):
        text = normalize_whitespace(tag.get_text(" ", strip=True))
        if len(text) >= 30:
            paragraphs.append(text)
    return dedupe_preserve_order(paragraphs)


def extract_full_text(soup: BeautifulSoup) -> str:
    text = normalize_whitespace(soup.get_text("\n", strip=True))
    return text


def normalize_phone(phone: str) -> str | None:
    digits = re.sub(r"\D", "", phone)
    if len(digits) == 12 and digits.startswith("998"):
        local = digits[3:]
    elif len(digits) == 9:
        local = digits
    else:
        return None
    return f"+998 {local[0:2]} {local[2:5]} {local[5:7]} {local[7:9]}"


def extract_phones(soup: BeautifulSoup, full_text: str) -> list[str]:
    raw_candidates = [anchor.get("href", "").replace("tel:", "").strip() for anchor in soup.select("a[href^='tel:']")]
    raw_candidates.extend(PHONE_RE.findall(full_text))
    phones: list[str] = []
    for candidate in raw_candidates:
        phone = normalize_phone(candidate)
        if phone:
            phones.append(phone)
    return dedupe_preserve_order(phones)


def extract_emails(soup: BeautifulSoup, full_text: str) -> list[str]:
    emails = [anchor.get("href", "").replace("mailto:", "").strip() for anchor in soup.select("a[href^='mailto:']")]
    emails.extend(EMAIL_RE.findall(full_text))
    return dedupe_preserve_order([email.lower() for email in emails if email])


def extract_social_links(soup: BeautifulSoup) -> dict[str, list[str]]:
    social_links: dict[str, list[str]] = {}
    for anchor in soup.select("a[href]"):
        href = anchor.get("href", "").strip()
        if not href:
            continue
        host = urlparse(href).netloc.lower().replace("www.", "")
        platform = SOCIAL_HOSTS.get(host)
        if not platform:
            continue
        social_links.setdefault(platform, []).append(href)
    return {platform: dedupe_preserve_order(links) for platform, links in social_links.items()}


def extract_links(soup: BeautifulSoup, current_url: str, main_host_prefix: str) -> tuple[list[str], list[str]]:
    internal_links: list[str] = []
    external_links: list[str] = []
    for anchor in soup.select("a[href]"):
        href = anchor.get("href", "").strip()
        if not href or href.startswith(("javascript:", "mailto:", "tel:")):
            continue
        absolute_url = canonicalize_url(urljoin(current_url, href))
        if is_allowed_url(absolute_url, main_host_prefix=main_host_prefix):
            internal_links.append(absolute_url)
        else:
            parsed = urlparse(absolute_url)
            if parsed.scheme in {"http", "https"} and parsed.netloc:
                external_links.append(absolute_url)
    return dedupe_preserve_order(internal_links), dedupe_preserve_order(external_links)


def extract_key_value_lines(paragraphs: list[str]) -> list[dict[str, str]]:
    key_values: list[dict[str, str]] = []
    for paragraph in paragraphs:
        if ":" not in paragraph:
            continue
        label, value = paragraph.split(":", 1)
        label = normalize_whitespace(label)
        value = normalize_whitespace(value)
        if not label or not value:
            continue
        if len(label) > 40 or len(value) > 300:
            continue
        key_values.append({"label": label, "value": value})
    unique_pairs: list[dict[str, str]] = []
    seen: set[tuple[str, str]] = set()
    for pair in key_values:
        signature = (pair["label"], pair["value"])
        if signature in seen:
            continue
        seen.add(signature)
        unique_pairs.append(pair)
    return unique_pairs


def looks_like_project_name(value: str) -> bool:
    text = normalize_whitespace(value)
    if len(text) > 60 or len(text) < 2:
        return False
    if ":" in text:
        return False
    return bool(PROJECT_NAME_RE.match(text))


def extract_project_cards(paragraphs: list[str]) -> list[dict[str, str]]:
    cards: list[dict[str, str]] = []
    seen: set[tuple[str, str, str, str]] = set()
    for paragraph in paragraphs:
        if "Toifa:" not in paragraph and "Klass:" not in paragraph and "Class:" not in paragraph:
            continue
        name = ""
        if " Toifa:" in paragraph:
            prefix = paragraph.split(" Toifa:", 1)[0]
        elif " Klass:" in paragraph:
            prefix = paragraph.split(" Klass:", 1)[0]
        else:
            prefix = paragraph.split(" Class:", 1)[0]
        tokens = [token for token in prefix.split() if token]
        for index in range(len(tokens)):
            candidate = " ".join(tokens[index:])
            if looks_like_project_name(candidate):
                name = candidate
                break

        category_match = re.search(r"(?:Toifa|Klass|Class|Category):\s*(.*?)(?:\s+Manzil:|\s+Address:|\s+Topshirish:|$)", paragraph)
        address_match = re.search(r"(?:Manzil|Address|Adres|Адрес):\s*(.*?)(?:\s+Topshirish:|\s+Completion:|$)", paragraph)
        handover_match = re.search(r"(?:Topshirish|Completion|Сдача):\s*(.*)$", paragraph)

        category = normalize_whitespace(category_match.group(1)) if category_match else ""
        address = normalize_whitespace(address_match.group(1)) if address_match else ""
        completion = normalize_whitespace(handover_match.group(1)) if handover_match else ""
        if not (name and (category or address or completion)):
            continue

        signature = (name, category, address, completion)
        if signature in seen:
            continue
        seen.add(signature)
        cards.append(
            {
                "name": name,
                "category": category,
                "address": address,
                "handover": completion,
            }
        )
    return cards


def find_first_match(patterns: list[str], text: str) -> str:
    for pattern in patterns:
        match = re.search(pattern, text, flags=re.IGNORECASE | re.DOTALL)
        if match:
            return normalize_whitespace(match.group(1))
    return ""


def extract_project_detail(
    url: str,
    title_tag: str,
    description_tag: str,
    full_text: str,
    headings: list[str],
    paragraphs: list[str],
    phones: list[str],
    emails: list[str],
) -> dict[str, Any] | None:
    if classify_page(url) != "project_detail":
        return None

    project_name = normalize_whitespace(title_tag.split("|", 1)[0])
    if not project_name:
        parsed = urlparse(url)
        project_name = normalize_whitespace(parsed.path.rstrip("/").split("/")[-1].replace("-", " ").upper())

    stats = {
        "blocks": find_first_match([r"(\d[\d\s]*)\s+Blocks"], full_text),
        "apartments": find_first_match([r"(\d[\d\s]*)\s+Apartments"], full_text),
        "phases": find_first_match([r"(\d[\d\s]*)\s+Phases"], full_text),
        "project_area": find_first_match([r"(\d[\d\s]*\s*m²,\s*project area)"], full_text),
    }

    status = find_first_match(
        [
            rf"{re.escape(project_name)}\s+(Ongoing Sales|Sales ongoing|Completed|Ready|Sold out)",
            r"Home\s+Projects\s+.*?\s+(Ongoing Sales|Sales ongoing|Completed|Ready|Sold out)",
        ],
        full_text,
    )
    guarantee = find_first_match([r"(Apartments are insured for \d+\s+years)"], full_text)
    address = find_first_match(
        [
            r"Project Address:\s*(.*?)\s*How to get there",
            r"(\d+[A-Za-z]?\s+[^.]{10,140}?District,\s*Tashkent)",
        ],
        full_text,
    )
    working_hours = find_first_match(
        [
            r"Working hours:\s*(.*?)\s*Address:",
            r"Working hours:\s*(.*?)\s*Our social media:",
        ],
        full_text,
    )

    about_text = ""
    for paragraph in paragraphs:
        if description_tag and description_tag[:80] in paragraph:
            about_text = paragraph
            break
    if not about_text:
        about_text = description_tag

    section_titles = [heading for heading in headings if heading and heading != project_name]

    feature_keywords = (
        "Unique architecture",
        "Facade materials",
        "Reinforced concrete frame",
        "Modern playgrounds",
        "Sports areas",
        "Open-air Cinema",
        "Choyxona",
        "Summer children",
        "Bakery",
        "Guest Room",
        "Children’s Playroom",
        "safe and high-speed elevators",
        "Comfortable waiting areas",
        "Dry cleaning",
        "Through entrances",
    )
    highlights = [
        paragraph
        for paragraph in paragraphs
        if any(keyword.lower() in paragraph.lower() for keyword in feature_keywords)
    ]

    return {
        "name": project_name,
        "url": url,
        "status": status,
        "guarantee": guarantee,
        "description": about_text,
        "address": address,
        "phones": phones,
        "emails": emails,
        "working_hours": working_hours,
        "section_titles": section_titles,
        "stats": stats,
        "highlights": dedupe_preserve_order(highlights)[:12],
    }


def build_page_record(url: str, html: str, main_host_prefix: str) -> dict[str, Any]:
    soup = BeautifulSoup(html, "html.parser")
    clean_soup(soup)

    full_text = extract_full_text(soup)
    headings = extract_headings(soup)
    paragraphs = extract_paragraphs(soup)
    internal_links, external_links = extract_links(soup, url, main_host_prefix=main_host_prefix)
    title_tag = soup.title.get_text(strip=True) if soup.title else ""
    description_tag = ""
    description = soup.find("meta", attrs={"name": "description"})
    if description and description.get("content"):
        description_tag = normalize_whitespace(description["content"])
    phones = extract_phones(soup, full_text)
    emails = extract_emails(soup, full_text)

    return {
        "url": url,
        "page_type": classify_page(url),
        "title": title_tag,
        "description": description_tag,
        "headings": headings,
        "paragraphs": paragraphs,
        "full_text": full_text,
        "phones": phones,
        "emails": emails,
        "social_links": extract_social_links(soup),
        "internal_links": internal_links,
        "external_links": external_links,
        "key_values": extract_key_value_lines(paragraphs),
        "project_cards": extract_project_cards(paragraphs),
        "project_detail": extract_project_detail(
            url=url,
            title_tag=title_tag,
            description_tag=description_tag,
            full_text=full_text,
            headings=headings,
            paragraphs=paragraphs,
            phones=phones,
            emails=emails,
        ),
    }


def aggregate_summary(start_url: str, pages: list[dict[str, Any]], errors: list[dict[str, str]]) -> dict[str, Any]:
    phones = dedupe_preserve_order([phone for page in pages for phone in page["phones"]])
    emails = dedupe_preserve_order([email for page in pages for email in page["emails"]])
    page_types = Counter(page["page_type"] for page in pages)

    social_links: dict[str, list[str]] = {}
    for page in pages:
        for platform, links in page["social_links"].items():
            social_links.setdefault(platform, []).extend(links)
    social_links = {platform: dedupe_preserve_order(links) for platform, links in social_links.items()}

    project_cards: list[dict[str, str]] = []
    seen_projects: set[tuple[str, str, str, str]] = set()
    for page in pages:
        for project in page["project_cards"]:
            signature = (
                project.get("name", ""),
                project.get("category", ""),
                project.get("address", ""),
                project.get("handover", ""),
            )
            if signature in seen_projects:
                continue
            seen_projects.add(signature)
            project_cards.append(project)
    project_details = [page["project_detail"] for page in pages if page.get("project_detail")]

    return {
        "start_url": start_url,
        "pages_crawled": len(pages),
        "page_types": dict(page_types),
        "phones": phones,
        "emails": emails,
        "social_links": social_links,
        "project_cards": project_cards,
        "project_details": project_details,
        "errors": errors,
        "urls": [page["url"] for page in pages],
    }


def url_to_slug(url: str) -> str:
    parsed = urlparse(url)
    host = parsed.netloc.replace(".", "_")
    path = parsed.path.strip("/").replace("/", "_") or "home"
    query = parsed.query.replace("&", "_").replace("=", "-")
    slug = f"{host}_{path}"
    if query:
        slug = f"{slug}_{query}"
    return re.sub(r"[^A-Za-z0-9_-]+", "_", slug).strip("_")


def write_outputs(out_dir: Path, pages: list[dict[str, Any]], summary: dict[str, Any]) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    texts_dir = out_dir / "texts"
    texts_dir.mkdir(parents=True, exist_ok=True)

    (out_dir / "pages.json").write_text(json.dumps(pages, ensure_ascii=False, indent=2), encoding="utf-8")
    (out_dir / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")

    with (out_dir / "pages.jsonl").open("w", encoding="utf-8") as handle:
        for page in pages:
            handle.write(json.dumps(page, ensure_ascii=False) + "\n")

    for page in pages:
        text_path = texts_dir / f"{url_to_slug(page['url'])}.txt"
        text_path.write_text(page["full_text"], encoding="utf-8")


def crawl_site(start_url: str, max_pages: int, delay_seconds: float, timeout: int) -> tuple[list[dict[str, Any]], list[dict[str, str]]]:
    session = requests.Session()
    session.headers.update({"User-Agent": USER_AGENT})
    main_host_prefix = derive_main_host_prefix(start_url)

    queue: deque[str] = deque([canonicalize_url(start_url)])
    visited: set[str] = set()
    pages: list[dict[str, Any]] = []
    errors: list[dict[str, str]] = []

    while queue and len(pages) < max_pages:
        url = queue.popleft()
        if url in visited or not is_allowed_url(url, main_host_prefix=main_host_prefix):
            continue
        visited.add(url)

        html, error = fetch_html(session, url, timeout=timeout)
        if error:
            errors.append({"url": url, "error": error})
            continue

        page = build_page_record(url, html, main_host_prefix=main_host_prefix)
        pages.append(page)

        for link in page["internal_links"]:
            if link not in visited:
                queue.append(link)

        time.sleep(delay_seconds)

    return pages, errors


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Crawl and extract structured content from the Murad Buildings website.")
    parser.add_argument("--start-url", default=DEFAULT_START_URL, help="Start page for the crawl.")
    parser.add_argument("--out-dir", default=str(DEFAULT_OUT_DIR), help="Directory where JSON and text outputs will be written.")
    parser.add_argument("--max-pages", type=int, default=DEFAULT_MAX_PAGES, help="Maximum number of HTML pages to crawl.")
    parser.add_argument("--delay-seconds", type=float, default=DEFAULT_DELAY_SECONDS, help="Delay between requests.")
    parser.add_argument("--timeout", type=int, default=20, help="Per-request timeout in seconds.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    start_url = canonicalize_url(args.start_url)
    out_dir = Path(args.out_dir)

    pages, errors = crawl_site(
        start_url=start_url,
        max_pages=args.max_pages,
        delay_seconds=args.delay_seconds,
        timeout=args.timeout,
    )
    summary = aggregate_summary(start_url, pages, errors)
    write_outputs(out_dir, pages, summary)

    print(f"Crawled {len(pages)} page(s)")
    print(f"Saved outputs to {out_dir}")
    if summary["phones"]:
        print(f"Phones: {summary['phones']}")
    if summary["emails"]:
        print(f"Emails: {summary['emails']}")
    if summary["project_cards"]:
        print(f"Projects found: {len(summary['project_cards'])}")
    if errors:
        print(f"Errors: {len(errors)}")


if __name__ == "__main__":
    main()
