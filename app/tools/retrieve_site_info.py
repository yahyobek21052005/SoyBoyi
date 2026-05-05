from smolagents import tool
from app.db import get_connection


@tool
def retrieve_site_info(query: str = None, project_name: str = None, search_text: str = None) -> dict:
    """
    Retrieve official website info from database.

    Args:
        query: type of query (company_contacts, company_info, project_info, search_website)
        project_name: project name like SOY BO'YI, C1
        search_text: keyword text for searching website pages
    """
    conn = get_connection()
    cur = conn.cursor()

    normalized_query = (query or "").strip().lower()

    try:
        if normalized_query in ["company_contacts", "contacts", "contact"]:
            cur.execute("""
                SELECT DISTINCT jsonb_array_elements_text(phones)
                FROM website_pages
                WHERE jsonb_array_length(phones) > 0
            """)
            phones = [row[0] for row in cur.fetchall()]

            cur.execute("""
                SELECT DISTINCT jsonb_array_elements_text(emails)
                FROM website_pages
                WHERE jsonb_array_length(emails) > 0
            """)
            emails = [row[0] for row in cur.fetchall()]

            cur.execute("""
                SELECT DISTINCT address, working_hours
                FROM website_project_details
                WHERE address IS NOT NULL AND address <> ''
            """)
            offices = [
                {"address": row[0], "working_hours": row[1]}
                for row in cur.fetchall()
            ]

            return {
                "phones": phones,
                "emails": emails,
                "offices": offices
            }

        elif normalized_query in ["company_info", "company", "about"]:
            if search_text:
                cur.execute("""
                    SELECT title, url, description, LEFT(full_text, 700) AS snippet
                    FROM website_pages
                    WHERE LOWER(title) LIKE LOWER(%s)
                       OR LOWER(description) LIKE LOWER(%s)
                       OR LOWER(full_text) LIKE LOWER(%s)
                    ORDER BY page_id
                    LIMIT 5
                """, (
                    f"%{search_text}%",
                    f"%{search_text}%",
                    f"%{search_text}%"
                ))
            else:
                cur.execute("""
                    SELECT title, url, description, LEFT(full_text, 700) AS snippet
                    FROM website_pages
                    ORDER BY page_id
                    LIMIT 5
                """)

            rows = cur.fetchall()
            if not rows:
                return {"error": "No matching company information found"}

            return {
                "pages": [
                    {
                        "title": row[0],
                        "url": row[1],
                        "description": row[2],
                        "snippet": row[3]
                    }
                    for row in rows
                ]
            }

        elif normalized_query in ["project_info", "project", "project_details"]:
            if not project_name:
                return {"error": "Project name is required"}

            cur.execute("""
                SELECT name, status, guarantee, description, address, phones, emails,
                       working_hours, blocks, apartments, phases, project_area, highlights
                FROM website_project_details
                WHERE LOWER(name) = LOWER(%s)
                   OR LOWER(name) LIKE LOWER(%s)
                LIMIT 1
            """, (project_name, f"%{project_name}%"))

            row = cur.fetchone()
            if not row:
                return {"error": "Project not found"}

            return {
                "name": row[0],
                "status": row[1],
                "guarantee": row[2],
                "description": row[3],
                "address": row[4],
                "phones": row[5],
                "emails": row[6],
                "working_hours": row[7],
                "blocks": row[8],
                "apartments": row[9],
                "phases": row[10],
                "project_area": row[11],
                "highlights": row[12],
            }

        elif normalized_query in ["search_website", "website_search", "search"]:
            if not search_text:
                return {"error": "Search text is required"}

            cur.execute("""
                SELECT title, url, description, LEFT(full_text, 500) AS snippet
                FROM website_pages
                WHERE LOWER(title) LIKE LOWER(%s)
                   OR LOWER(description) LIKE LOWER(%s)
                   OR LOWER(full_text) LIKE LOWER(%s)
                ORDER BY page_id
                LIMIT 10
            """, (
                f"%{search_text}%",
                f"%{search_text}%",
                f"%{search_text}%"
            ))

            rows = cur.fetchall()
            if not rows:
                return {"error": "No matching website information found"}

            return {
                "results": [
                    {
                        "title": row[0],
                        "url": row[1],
                        "description": row[2],
                        "snippet": row[3]
                    }
                    for row in rows
                ]
            }

        else:
            if search_text:
                cur.execute("""
                    SELECT title, url, description, LEFT(full_text, 500) AS snippet
                    FROM website_pages
                    WHERE LOWER(title) LIKE LOWER(%s)
                       OR LOWER(description) LIKE LOWER(%s)
                       OR LOWER(full_text) LIKE LOWER(%s)
                    ORDER BY page_id
                    LIMIT 10
                """, (
                    f"%{search_text}%",
                    f"%{search_text}%",
                    f"%{search_text}%"
                ))

                rows = cur.fetchall()
                if rows:
                    return {
                        "results": [
                            {
                                "title": row[0],
                                "url": row[1],
                                "description": row[2],
                                "snippet": row[3]
                            }
                            for row in rows
                        ]
                    }

            return {"error": "Invalid query type"}

    finally:
        cur.close()
        conn.close()
