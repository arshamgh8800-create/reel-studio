# Tech - stack, hosting, domain, tools, security
Last updated: 2026-12-12
Nothing chosen yet. Fill a row only with a decision (and add it to `decisions.md`).

| ID | item | choice | status |
|---|---|---|---|
| T01 | Site type | P01 = static one-page site (plain HTML/CSS/JS), no backend | PLANNED |
| T02 | Code location | `site/` at the repo root | PLANNED |
| T03 | Hosting | TBD (static host; free tier is enough for P01) | OPEN |
| T04 | Domain | TBD (Q02) | OPEN |
| T05 | Email list tool | TBD (phase 4) | OPEN |
| T06 | Payments / checkout | TBD (Q01) | OPEN |
| T07 | Analytics | TBD (privacy-friendly, no cookie banner needed if possible) | OPEN |
| T08 | Videos on the page | compressed mp4 (H.264, muted autoplay) or YouTube embed | OPEN |

## Security (rule 11)
- Never commit: API keys, payment keys, passwords, customer emails / orders. Keys live only in the host's env settings.
- Forms must not expose an email address in plain HTML (spam).
