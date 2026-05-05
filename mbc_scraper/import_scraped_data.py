from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

from psycopg2.extras import Json

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.db import get_connection


DEFAULT_SCRAPER_DIR = Path("mbc_scraper")


def parse_int(value: Any) -> int | None:
    if value is None:
        return None
    digits = re.sub(r"\D", "", str(value))
    if not digits:
        return None
    return int(digits)


def load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def discover_output_dirs(scraper_dir: Path) -> list[Path]:
    output_dirs: list[Path] = []
    for path in sorted(scraper_dir.iterdir()):
        if not path.is_dir():
            continue
        if not path.name.startswith("output_"):
            continue
        if (path / "summary.json").is_file() and (path / "pages.json").is_file():
            output_dirs.append(path)
    return output_dirs


def upsert_scrape_run(cur, source_folder: str, summary: dict[str, Any]) -> None:
    cur.execute(
        """
        INSERT INTO website_scrape_runs (
            source_folder,
            start_url,
            pages_crawled,
            page_types,
            phones,
            emails,
            social_links,
            project_cards,
            project_details,
            errors,
            urls,
            updated_at
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, NOW())
        ON CONFLICT (source_folder)
        DO UPDATE SET
            start_url = EXCLUDED.start_url,
            pages_crawled = EXCLUDED.pages_crawled,
            page_types = EXCLUDED.page_types,
            phones = EXCLUDED.phones,
            emails = EXCLUDED.emails,
            social_links = EXCLUDED.social_links,
            project_cards = EXCLUDED.project_cards,
            project_details = EXCLUDED.project_details,
            errors = EXCLUDED.errors,
            urls = EXCLUDED.urls,
            updated_at = NOW()
        """,
        (
            source_folder,
            summary.get("start_url", ""),
            summary.get("pages_crawled", 0),
            Json(summary.get("page_types", {})),
            Json(summary.get("phones", [])),
            Json(summary.get("emails", [])),
            Json(summary.get("social_links", {})),
            Json(summary.get("project_cards", [])),
            Json(summary.get("project_details", [])),
            Json(summary.get("errors", [])),
            Json(summary.get("urls", [])),
        ),
    )


def upsert_page(cur, source_folder: str, page: dict[str, Any]) -> None:
    cur.execute(
        """
        INSERT INTO website_pages (
            source_folder,
            url,
            page_type,
            title,
            description,
            headings,
            paragraphs,
            full_text,
            phones,
            emails,
            social_links,
            internal_links,
            external_links,
            key_values,
            project_cards,
            project_detail,
            updated_at
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, NOW())
        ON CONFLICT (source_folder, url)
        DO UPDATE SET
            page_type = EXCLUDED.page_type,
            title = EXCLUDED.title,
            description = EXCLUDED.description,
            headings = EXCLUDED.headings,
            paragraphs = EXCLUDED.paragraphs,
            full_text = EXCLUDED.full_text,
            phones = EXCLUDED.phones,
            emails = EXCLUDED.emails,
            social_links = EXCLUDED.social_links,
            internal_links = EXCLUDED.internal_links,
            external_links = EXCLUDED.external_links,
            key_values = EXCLUDED.key_values,
            project_cards = EXCLUDED.project_cards,
            project_detail = EXCLUDED.project_detail,
            updated_at = NOW()
        """,
        (
            source_folder,
            page.get("url", ""),
            page.get("page_type", ""),
            page.get("title", ""),
            page.get("description", ""),
            Json(page.get("headings", [])),
            Json(page.get("paragraphs", [])),
            page.get("full_text", ""),
            Json(page.get("phones", [])),
            Json(page.get("emails", [])),
            Json(page.get("social_links", {})),
            Json(page.get("internal_links", [])),
            Json(page.get("external_links", [])),
            Json(page.get("key_values", [])),
            Json(page.get("project_cards", [])),
            Json(page.get("project_detail")) if page.get("project_detail") is not None else None,
        ),
    )


def upsert_project_detail(cur, source_folder: str, project_detail: dict[str, Any]) -> None:
    stats = project_detail.get("stats", {}) or {}
    cur.execute(
        """
        INSERT INTO website_project_details (
            source_folder,
            name,
            url,
            status,
            guarantee,
            description,
            address,
            phones,
            emails,
            working_hours,
            section_titles,
            blocks,
            apartments,
            phases,
            project_area,
            highlights,
            raw_project_detail,
            updated_at
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, NOW())
        ON CONFLICT (source_folder, url)
        DO UPDATE SET
            name = EXCLUDED.name,
            status = EXCLUDED.status,
            guarantee = EXCLUDED.guarantee,
            description = EXCLUDED.description,
            address = EXCLUDED.address,
            phones = EXCLUDED.phones,
            emails = EXCLUDED.emails,
            working_hours = EXCLUDED.working_hours,
            section_titles = EXCLUDED.section_titles,
            blocks = EXCLUDED.blocks,
            apartments = EXCLUDED.apartments,
            phases = EXCLUDED.phases,
            project_area = EXCLUDED.project_area,
            highlights = EXCLUDED.highlights,
            raw_project_detail = EXCLUDED.raw_project_detail,
            updated_at = NOW()
        """,
        (
            source_folder,
            project_detail.get("name", ""),
            project_detail.get("url", ""),
            project_detail.get("status", ""),
            project_detail.get("guarantee", ""),
            project_detail.get("description", ""),
            project_detail.get("address", ""),
            Json(project_detail.get("phones", [])),
            Json(project_detail.get("emails", [])),
            project_detail.get("working_hours", ""),
            Json(project_detail.get("section_titles", [])),
            parse_int(stats.get("blocks")),
            parse_int(stats.get("apartments")),
            parse_int(stats.get("phases")),
            stats.get("project_area", ""),
            Json(project_detail.get("highlights", [])),
            Json(project_detail),
        ),
    )


def import_output_dir(cur, output_dir: Path) -> tuple[int, int]:
    source_folder = output_dir.name
    summary = load_json(output_dir / "summary.json")
    pages = load_json(output_dir / "pages.json")

    upsert_scrape_run(cur, source_folder=source_folder, summary=summary)

    page_count = 0
    project_count = 0
    for page in pages:
        upsert_page(cur, source_folder=source_folder, page=page)
        page_count += 1

        project_detail = page.get("project_detail")
        if project_detail:
            upsert_project_detail(cur, source_folder=source_folder, project_detail=project_detail)
            project_count += 1

    return page_count, project_count


def import_all_scraped_data(scraper_dir: Path) -> None:
    output_dirs = discover_output_dirs(scraper_dir)
    if not output_dirs:
        print(f"No scraper output folders found in {scraper_dir}")
        return

    conn = get_connection()
    cur = conn.cursor()
    try:
        total_pages = 0
        total_projects = 0
        for output_dir in output_dirs:
            page_count, project_count = import_output_dir(cur, output_dir)
            total_pages += page_count
            total_projects += project_count
            print(
                f"Imported {output_dir.name}: "
                f"{page_count} page(s), {project_count} project detail(s)"
            )

        conn.commit()
        print(f"Done. Total imported: {total_pages} page(s), {total_projects} project detail(s)")
    except Exception:
        conn.rollback()
        raise
    finally:
        cur.close()
        conn.close()


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Import scraped mbc.uz JSON files into PostgreSQL tables."
    )
    parser.add_argument(
        "--scraper-dir",
        default=str(DEFAULT_SCRAPER_DIR),
        help="Folder containing output_* scraper result directories.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    import_all_scraped_data(Path(args.scraper_dir))


if __name__ == "__main__":
    main()
