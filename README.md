# Internship discovery engine — starter
Generic public code only. Keep personal profile, resume links, recruiter records and credentials private.

Python 3.11+ (standard library only). Copy `boards.example.json` to `boards.json` and add verified employer boards as objects with `vendor` (`greenhouse`, `lever`, `ashby`), `handle`, and `company`. Empty configuration intentionally makes no board requests. Run `python collector.py`. Optionally configure FIRECRAWL_API_KEY in your environment and pass `--firecrawl-query 'forensic science internship India'` (consumes credits). Do not commit results or secrets.

Every candidate is review-only. ATS listings establish presence on a board, not eligibility. Full JD review must establish mandatory qualifications, skills, location, dates, duration and current application status. Firecrawl search results are unverified. Workday and ordinary web search are separate discovery sources, not implemented by this script. No email sending or application submission functions exist. ChatGPT web search and Supabase/Gmail connectors are not directly callable from a Python script via a ChatGPT subscription.

Planned deployment: scheduled ChatGPT connector runs (web search, Firecrawl, Supabase and Gmail drafts), plus optional external ATS collection. Database and dashboard synchronization are not implemented in this starter. No scheduler is enabled in this package.
