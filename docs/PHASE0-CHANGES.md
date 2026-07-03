# Phase 0 Editorial Changes — Summary
_Applied by: Sara | Date: 2026-04-03_

---

F1: Task type count consistency — Merged code_generation and code_complex in Table 1 into a single row (9 rows total) with note "code_generation includes a complexity modifier; simple and complex variants route differently (see Section 7)". Updated Abstract "six task types" → "six of the nine task types, forming the strategy comparison cohort". Updated Section 7 intro to remove the "ten-row routing table" language. All prose now consistently says "nine task types".

F2: Wave 4 batch pinning — Added explicit sentence in Section 5.3 (before Table 4): "Wave 4 scorecard results use only the original collection batch: runs completed before 2026-03-31 06:00 UTC, corresponding to git commit 3a80953. Subsequent Wave 5 additions are excluded from this cohort comparison; cumulative strategy averages across the full dataset differ from the figures below."

F3: Statistical methodology (TOST/ΔSOE) — Renamed SEOI → ΔSOE throughout. Added pre-registered framing in Section 3.3 TOST paragraph. Rewrote W5-B result: "The gap (0.64 pts) exceeds our pre-specified ΔSOE of 0.5 — we conclude the gap is practically significant." Updated structured output routing implication and equivalence claims to use ΔSOE framing. Fixed all remaining SEOI/ΔSOE label inconsistencies in footnotes and sensitivity table.

F4: Prompt diversity honesty — Rewrote Section 3.3 prompt diversity table with actual DB counts (mmlu=1, data_generation=2, math=2, sql=2, structured-output=2, instruction-following=3, debugging=4, code=10, algorithm=32). Added explicit preliminary caveats for tasks with 1–2 prompts. Updated Table 2a (Section 4.8) to match. Added Appendix A: Prompt Diversity with full table and honest caveat text.

F5: Programmatic scoring acknowledgment — Added new paragraph "Programmatic test score coverage (database `test_score` field)" in Section 3.3, explicitly naming the DB field, listing task types and run counts (SQL 173, code 81, algorithm 69, structured-output 50, math 34), noting these provide objective bias-free validation, and flagging cross-correlation analysis as Wave 7 Phase 2 work in progress.

F6: Limitations expansion (Section 8.7) — Replaced single W5-E bullet with three new explicit bullets: (1) W5-E complexity amplification n=5 directional pending replication at n=10; (2) instruction-following higher uncertainty due to judge self-preference bias, human eval planned mitigation; (3) math and MMLU routing recommendations based on 2 and 1 prompts respectively prior to Wave 7, treated as preliminary.

F7: Math contradiction fix — Updated Section 6.6 with correct Wave 6 data: n=36 local-routed at 8.93 avg (not n=11 at 9.53). Gap is 0.83 pts, exceeding ΔSOE — moved math from Tier 1 to Tier 2 (local-first, optional Sonnet escalation). Updated TOST results table (Section 3.3), Table 2b, Table 6, Section 7.1 (removed math from Tier 1), Section 7.2 (added math to Tier 2), Section 9 Conclusion, and Abstract to align. Removed all "pending further evaluation" language. Updated final policy average from 8.86 to 8.79, quality ratio from 96.8% to 96.1%. Updated "four Tier 2 types" → "five Tier 2 types".

F8: README consistency note — Added HTML comment `<!-- TODO: README Wave 4 scorecard needs updating — separate Wave 4 cohort from cumulative averages. Kit task. -->` near the top of paper-full-draft.md, immediately after the draft date line.
