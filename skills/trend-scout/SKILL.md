---
name: trend-scout
description: Use when the user wants trending / viral topics in the discipline, habit-building and self-improvement niche (YouTube Shorts, long YouTube, Instagram Reels, TikTok) to remake as new reels. Finds the highest-view outliers with the vidIQ connector and returns a ranked list of remakeable topics.
---

# Trend scout: what is blowing up in the niche right now

Answer in Persian, short. Topics/reel text stay in English. Costs 5 vidIQ credits per call (about 15 credits per run).

## Run these 3 calls in parallel (vidIQ connector, load with ToolSearch first)
1. `vidiq_outliers` - keyword "discipline habits self improvement", contentType `short`, language `en`,
   sort `viewCount`, minViews 500000, limit 40 (defaults to recent Shorts).
2. `vidiq_outliers` - keyword "discipline routine habit building", contentType `long`, language `en`,
   sort `viewCount`, minViews 500000, publishedWithin `oneYear`, limit 30.
3. `vidiq_instagram_tiktok_outlier_search` - query "discipline, habit building, self-improvement, locked in routine,
   dopamine detox, monk mode", audienceQuery `Culture/Region: English-speaking; Global: true; Demographics: young men
   16-30 into self-improvement and discipline;`, resultsPerPlatform 25, sort `views`, viewsMin 300000,
   datePostedAfter = 3 months ago. The result is big: it is saved to a file; parse it with a small python regex
   (handle, views, URL, reel_concept, hook text).

## Turn videos into topics
- Group videos by idea (many channels copy the same format; a format seen 2+ times = proven).
- Rank by total views of the group, then by breakout score (views / channel median).
- Drop only: done topics (see "Made so far" in `skills/library/README.md`), region-only content
  (e.g. Hindi exam motivation), re-uploads. **KEEP lust / NoFap / porn-addiction / semen-retention / cheap-dopamine
  topics** - the user wants them (8 Dec: "they are useful and have their own audience").
- Also search by FORMAT, not only topic: `vidiq_instagram_tiktok_outlier_search` with `embeddingType: "format"`
  (race of labelled mindsets, split-screen "X vs Y", story / metaphor animation, before-after). Group results by format.
- For each topic give: proven views + example link, our angle in the UI-explainer style with the mascot, and a hook line.
- Save the run as `skills/library/topics/trends-YYYY-MM.md`, update the plan in `skills/library/README.md`, commit + push.

## After a run
- File new formats / topics into `skills/rules-script/references/formats.md` under the right format (do not just append
  a list), and keep proof links in the dated trends file.
