# Code Task Rubric

Score each dimension 0-10:

**Correctness (40%):** Does the code solve the stated problem? Does it handle the basic cases?

**Completeness (20%):** Is the solution complete? Are there missing pieces?

**Code Quality (20%):** Is it readable? Well-structured? Idiomatic for the language?

**Robustness (20%):** Does it handle edge cases? Is there basic error handling?

---

## Evaluation Standards (per Artificial Analysis principle)

**Identical evaluation setup for all models** — every model is evaluated on exactly the same:
- Task prompt (no per-model modifications)
- Max iterations (default: 5 for code, 3 for HumanEval)
- Judge model (always Claude Sonnet 4.6 — never the same family as the model being judged)
- Test runner (pytest with identical timeout/environment)
- Hardware (same Mac Mini M4, same Ollama instance)

**Pairwise comparison methodology** (preferred over absolute scores for ranking):
- When two models score within 0.5 of each other on a task, run both again and compare head-to-head
- Swap evaluation order to control for positional bias
- Use pairwise win rate as the tiebreaker, not absolute average
- Minimum 5 runs per model/task pair before declaring a winner

**Never LLM-judge code correctness** — always execute:
- Tier 1 tasks: pytest pass rate is ground truth (60% weight), LLM judge is secondary (40%)
- HumanEval tasks: pytest pass@1 is the only metric — no LLM judge
- LLM judge is for style/quality dimensions only, never for "does it work?"

**Cross-family judging only:**
- Judge model must not be from the same family as the model under evaluation
- Current judge: Claude Sonnet 4.6 (Anthropic) — valid for all Ollama models
- If evaluating a Claude model, switch judge to GPT-4o or Gemini

**Statistical validity:**
- Minimum 5 runs per model/task before publishing results
- Report avg ± range, not just avg
- Flag any task where a model shows >2 point variance across runs (high instability)
