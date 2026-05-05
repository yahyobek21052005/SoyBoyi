CREATE TABLE IF NOT EXISTS website_scrape_runs (
    source_folder TEXT PRIMARY KEY,
    start_url TEXT NOT NULL,
    pages_crawled INT NOT NULL DEFAULT 0,
    page_types JSONB NOT NULL DEFAULT '{}'::jsonb,
    phones JSONB NOT NULL DEFAULT '[]'::jsonb,
    emails JSONB NOT NULL DEFAULT '[]'::jsonb,
    social_links JSONB NOT NULL DEFAULT '{}'::jsonb,
    project_cards JSONB NOT NULL DEFAULT '[]'::jsonb,
    project_details JSONB NOT NULL DEFAULT '[]'::jsonb,
    errors JSONB NOT NULL DEFAULT '[]'::jsonb,
    urls JSONB NOT NULL DEFAULT '[]'::jsonb,
    imported_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS website_pages (
    page_id SERIAL PRIMARY KEY,
    source_folder TEXT NOT NULL REFERENCES website_scrape_runs(source_folder) ON DELETE CASCADE,
    url TEXT NOT NULL,
    page_type TEXT,
    title TEXT,
    description TEXT,
    headings JSONB NOT NULL DEFAULT '[]'::jsonb,
    paragraphs JSONB NOT NULL DEFAULT '[]'::jsonb,
    full_text TEXT,
    phones JSONB NOT NULL DEFAULT '[]'::jsonb,
    emails JSONB NOT NULL DEFAULT '[]'::jsonb,
    social_links JSONB NOT NULL DEFAULT '{}'::jsonb,
    internal_links JSONB NOT NULL DEFAULT '[]'::jsonb,
    external_links JSONB NOT NULL DEFAULT '[]'::jsonb,
    key_values JSONB NOT NULL DEFAULT '[]'::jsonb,
    project_cards JSONB NOT NULL DEFAULT '[]'::jsonb,
    project_detail JSONB,
    imported_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE (source_folder, url)
);

CREATE TABLE IF NOT EXISTS website_project_details (
    project_id SERIAL PRIMARY KEY,
    source_folder TEXT NOT NULL REFERENCES website_scrape_runs(source_folder) ON DELETE CASCADE,
    name TEXT NOT NULL,
    url TEXT NOT NULL,
    status TEXT,
    guarantee TEXT,
    description TEXT,
    address TEXT,
    phones JSONB NOT NULL DEFAULT '[]'::jsonb,
    emails JSONB NOT NULL DEFAULT '[]'::jsonb,
    working_hours TEXT,
    section_titles JSONB NOT NULL DEFAULT '[]'::jsonb,
    blocks INT,
    apartments INT,
    phases INT,
    project_area TEXT,
    highlights JSONB NOT NULL DEFAULT '[]'::jsonb,
    raw_project_detail JSONB NOT NULL DEFAULT '{}'::jsonb,
    imported_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE (source_folder, url)
);

CREATE INDEX IF NOT EXISTS idx_website_pages_source_folder
    ON website_pages (source_folder);

CREATE INDEX IF NOT EXISTS idx_website_pages_page_type
    ON website_pages (page_type);

CREATE INDEX IF NOT EXISTS idx_website_pages_title_lower
    ON website_pages (LOWER(title));

CREATE INDEX IF NOT EXISTS idx_website_project_details_name_lower
    ON website_project_details (LOWER(name));

CREATE INDEX IF NOT EXISTS idx_website_pages_full_text_search
    ON website_pages
    USING GIN (
        to_tsvector(
            'simple',
            COALESCE(title, '') || ' ' || COALESCE(description, '') || ' ' || COALESCE(full_text, '')
        )
    );
