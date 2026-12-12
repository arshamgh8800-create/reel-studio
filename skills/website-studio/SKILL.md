---
name: website-studio
description: Use for anything about the user's future website(s) (Voidmind_SRD) - the reel-making service / portfolio page, the brand site with freebie + email list, shop, free tools (habit tracker / focus timer), media kit, payments, domain, hosting, page copy. Holds every decision, plan, page spec, offer, price and competitor note, in a strict filing order. Brand, cast and channel facts are NOT copied here: they are read from the video skills.
---

# Website Studio = the memory + rules of the user's website (strict order)

Status: NOTHING BUILT YET (2026-12-12). Current phase + next action: `references/plan.md` -> STATUS.

## New chat in 3 steps (nothing else needed)
1. `sed -n '/## STATUS/,/## Roadmap/p' skills/website-studio/references/plan.md` -> where we are + the ONE next action.
2. `tail -5 skills/website-studio/references/decisions.md` -> latest decisions.
3. Open ONLY the file of today's task (filing table below). Need brand / cast / channel facts -> "Sources of truth" table.

## Filing table - every kind of thing has ONE place (never two)
| thing | place (inside `skills/website-studio/`) |
|---|---|
| status, current phase, next action, roadmap tree | `references/plan.md` |
| every decision (dated, numbered, append-only) | `references/decisions.md` |
| what we sell: services, digital products, prices, bundles, payment methods | `references/offers.md` |
| sitemap + spec of every page (goal, sections, CTA, status) | `references/pages.md` |
| tech: stack, hosting, domain, email tool, analytics, legal pages, secrets policy | `references/tech.md` |
| competitor / reference sites (business model only, never copy design or story) | `references/competitors.md` |
| final English text of a page | `copy/<page-id>.md` (e.g. `copy/p01-portfolio.md`) |
| the built site code (when it exists) | `site/` at the repo root (never inside this skill) |
| open questions waiting for a fact or the user | `references/plan.md` -> OPEN QUESTIONS |

## Sources of truth (READ from here, never copy into this skill)
| need | read |
|---|---|
| channel names, handles, profile picture, user profile (city, tools, goals) | `skills/rules-core/SKILL.md` -> "The user" |
| brand look, colours, fonts, signatures, covers | `skills/rules-animation/SKILL.md` + palette constants in `skills/reel-studio/scripts/ui.py` |
| the 4 characters (Mo / Dee / Ob / Lu), styles, sprites | `skills/rules-animation/SKILL.md` + `skills/reel-studio/assets/` (`cast_all_states.png`) |
| what videos exist (samples for the portfolio) | `skills/library/shorts/made.md`, `media/shorts/<name>/` |
| current video status, credits, plans | `skills/library/README.md` -> STATUS |
| long videos / 66-day series (story to reuse on the site) | `skills/longform-studio/SKILL.md`, `skills/library/longs/66-days/` |
| text style, humanizer, sources | `skills/rules-script/SKILL.md` |
| monetization safety (YouTube) | `skills/rules-core/SKILL.md` |
If a fact is missing there, add it THERE (the matching skill), then link to it from here.

## FIXED RULES (strict - never break)
1. **One fact = one file.** Use the filing table. Never write the same fact in two files; link instead.
2. **IDs everywhere.** Pages `P01`, `P02`...; offers `O01`...; products `PR01`...; decisions `D001`...; open questions `Q01`...
   IDs never change and are never reused. A dropped item keeps its ID with status DROPPED.
3. **Fixed status words only:** `IDEA` -> `PLANNED` -> `IN PROGRESS` -> `DONE` -> `LIVE`, or `DROPPED` / `BLOCKED (<reason>)`.
4. **Dates** always `YYYY-MM-DD`. Every reference file starts with `Last updated: YYYY-MM-DD`; change it on every edit.
5. **Decisions are append-only.** Never edit or delete an old decision; write a new one: `Supersedes D00x`.
6. **Tables, not prose.** Lists of pages / offers / products / questions are always markdown tables with an ID column.
7. **Language:** talk to the user in Persian (short); everything ON the site (copy, product names, emails) in English
   (audience = US English, same as the videos).
8. **Brand = the channel.** Same name (Voidmind), same look, same cast as the videos. No new colours, fonts or characters.
9. **Trading / forex never on this site.** The trading bot is a separate brand (decision D004). No prices, balances or
   profit claims anywhere (same rule as the videos).
10. **Never copy a competitor.** From a reference site take only the business model (what is sold, how, what price
    band). Never its design, characters, story or wording.
11. **No secrets in the repo.** API keys, payment keys, passwords, customer emails = never committed (see `tech.md`).
12. **Honest selling.** No fake reviews, fake scarcity, fake counters, no income promises.
13. **Order of work:** money first (service page), audience second (freebie + email), product third (shop / tool).
    Do not start a later phase before the current one's "done when" line in `plan.md` is met, unless the user asks.

## Save rule (end of every website task, without being asked)
1. Update the file you changed (+ its `Last updated` date).
2. New decision -> append to `decisions.md`. Status changed -> update `plan.md` STATUS + the item's row.
3. Log the request in `skills/library/requests.md` (one line, like every other request).
4. Commit (short message) + push to `main` (and the working branch).

## Token saving
Read only the 3 steps above + the one file the task needs. Use `sed -n` / `grep` on the source-of-truth skills,
never whole files.
