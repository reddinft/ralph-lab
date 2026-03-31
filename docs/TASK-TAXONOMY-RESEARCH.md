# Task Taxonomy Research — Ralph Lab
*Archie / Research Agent — 2026-03-22*
*Purpose: Design the Ralph Lab task library for local model evaluation and routing*

---

## 1. Tier 1: Fully Objective

These task types produce reliable, deterministic scores with zero human judgment required. The evaluation mechanism is: run the output through an automated verifier that produces a binary pass/fail or exact-match score.

### What makes a task fully objective?
1. **Verifiable ground truth** — there is exactly one correct answer, or a finite, enumerable set of correct answers
2. **Automated execution** — the verifier can run without human interpretation (unit tests, answer parsers, constraint checkers)
3. **No ambiguity in scoring** — two independent evaluators always get the same score

### Benchmark examples and their mechanisms

**HumanEval** (164 problems, OpenAI 2021)
- Task: generate a Python function from a docstring + signature
- Metric: `pass@k` — model generates `n` samples, problem "passes" if any of `k` samples passes all hidden unit tests
- Formula: `pass@k = 1 - C(n-c, k) / C(n, k)` where `c` = correct samples
- Evaluation: functional correctness via execution — no text matching, just test pass/fail
- Weakness: small (164 problems), contamination risk (solutions are public), easy-medium band only

**MBPP** (974 problems, Google 2021)
- Task: Python function generation from natural language description
- Metric: `pass@1` (primarily) — same execution-based approach as HumanEval
- Evaluation: functional correctness, problems typically have 3 explicit test cases visible in prompt
- Difference from HumanEval: larger, entry-level, problems have more natural language variety

**GSM8K** (8,500 problems, OpenAI 2021)
- Task: grade-school math word problems requiring multi-step arithmetic
- Metric: `pass@1` — exact numerical answer match after parsing the final answer
- Evaluation: string extraction (look for final number after "####" delimiter), exact match
- Why it works: math has one correct numerical answer; chain-of-thought doesn't change the final number check
- Weakness: saturating (GPT-4 class models >95%), new harder variants (MATH, AIME) now needed

**MMLU** (57 subjects, 15,908 questions, Hendrycks et al. 2020)
- Task: 4-option multiple-choice across 57 subjects (STEM, humanities, social science, professional)
- Metric: accuracy — exact match to correct letter (A/B/C/D)
- Evaluation: letter prediction, random baseline = 25%, domain expert baseline ≈ 89.8%
- MMLU-Pro variant: 10 choices per question, harder, reduces guessing advantage
- Weakness: multiple-choice format limits depth of reasoning assessed; contamination suspected

**LiveCodeBench** (1,055+ problems, live-updated through 2025)
- Task: competitive programming problems from LeetCode, AtCoder, Codeforces
- Metric: `pass@k` with hidden test suites including edge cases
- Key advantage: problems filtered to post-model-training-cutoff dates → contamination-controlled
- Difficulty stratification: Easy / Medium / Hard, tagged by algorithmic paradigm (DP, Graph, Math, etc.)
- LiveCodeBench Pro (2025): Olympiad-level, annotated by competition medalists, Elo-rated difficulty
- Evaluation: execution against hidden tests with time/space bounds enforced

### What all Tier 1 tasks share:
- Output is **executable or enumerable** (code runs, answer is a number or letter)
- **No interpretation layer** between output and score
- Can be evaluated at **scale** on a laptop without API calls

---

## 2. Tier 2: Semi-Objective

These tasks have **structured outputs** and can be judged reliably with explicit rubrics, but require some interpretation. A good LLM judge or structured rubric yields high inter-rater agreement (>85%), but not the near-100% of Tier 1.

### What makes a task semi-objective?
1. **Structured output format** — there's a correct schema or format (JSON, SQL, structured summary)
2. **Rubric-decomposable** — the quality can be broken into sub-criteria each of which is near-binary
3. **Domain verifiable** — subject matter experts would agree highly on a rating, but it's not fully automatable

### Benchmark examples

**MATH dataset** (12,500 competition math problems, Hendrycks et al. 2021)
- Task: multi-step reasoning to solve AMC/AIME/Olympiad level problems
- Metric: exact expression match on final answer (LaTeX)
- Semi-objective because: final answer is exact-match, but intermediate reasoning steps require rubric judging for partial credit or step-by-step evaluation
- Different from GSM8K: expressions like `\frac{3}{4}` vs `0.75` require normalization — not pure exact match

**SWE-bench Verified** (500 real GitHub issues, OpenAI/Princeton)
- Task: AI agent must read a codebase, understand a real bug report, and produce a patch
- Metric: "resolved rate" — patch is applied to repo, full test suite is run in Docker container
- Why it's Tier 2: evaluation mechanism is execution-based, but requires containerized environment setup, multi-file context, and the "resolved" judgment depends on existing human-written tests
- Difficulty levels: Easy (≤15 min human), Medium (15min-1hr), Hard (≥1hr)
- SWE-bench vs HumanEval difficulty: HumanEval = isolated function in easy-medium range; SWE-bench = full codebase, multi-file, professional-grade

**SQL Generation benchmarks** (Spider, BIRD)
- Task: natural language question → SQL query
- Metric: execution accuracy (run both gold SQL and predicted SQL on database, check if result sets match)
- Semi-objective because: multiple valid SQL queries can produce same result; some queries produce "accidentally correct" results; schema understanding varies
- Spider exec accuracy is near-binary but edge cases require human triage

**Structured summarization with reference** (RAG evaluation, QA faithfulness)
- Task: given source document + question, generate answer/summary
- Metric: QAG Score (Question-Answer Generation) — generate QA pairs from reference, check if model's output answers them correctly
- Semi-objective because: question generation step introduces variance, but answer-checking is near-binary
- G-Eval framework (2023): decompose quality into rubric dimensions (faithfulness, completeness, conciseness), each scored 1-5 by LLM judge

**BIG-Bench Hard** (subset of BIG-Bench, 23 tasks)
- Task: tasks where chain-of-thought gives substantial improvement — logical deduction, multi-step tracking, causal reasoning
- Metric: task-specific (usually exact match on structured answer, e.g., a word, a number, a letter)
- Semi-objective because: tasks like "navigate" or "logical deduction" have exact answers but require complex setup that's harder to automatically verify for correctness of intermediate steps

### Why Tier 2 works with rubrics:
- Checklist-style rubrics (each item pass/fail) yield high reliability
- Avoid holistic 1-10 scales — decompose into binary sub-criteria
- G-Eval pattern: "Does the response contain X? (Yes/No)" × 5-8 criteria → sum = score

---

## 3. Tier 3: Fuzzy

High variance between evaluators, even with rubrics. Human judges disagree significantly. LLM judges introduce substantial bias. Only use when required for the use case you're actually building.

### What makes a task fuzzy?
1. **Multiple valid outputs** with genuinely different quality that depends on perspective
2. **Style and preference-dependent** — the "best" answer shifts with evaluator background/taste
3. **No ground truth** — there's no reference answer to compare against

### Examples

**Open-ended writing / creative tasks**
- Story generation, poem writing, essay drafts
- Human inter-rater agreement on "quality" typically 60-70% (Likert 1-5 scales)
- LLM judges show: verbosity bias (longer = better), style-over-substance, self-preference bias
- Research finding (ICLR 2025): LLM judge preferences "frequently do not correlate with concrete measures of safety, world knowledge, or adherence to instructions"

**Dialogue quality / conversational helpfulness**
- Chatbot response evaluation, multi-turn coherence, engagement
- MT-bench, Chatbot Arena use LLM-as-judge for pairwise comparisons
- Known failures: sycophancy (58.19% of samples in ChatGPT-4o / Claude-Sonnet / Gemini-1.5-Pro per 2025 study), positional bias (swapping order causes >10% accuracy shift), authority bias
- Agreement between LLM judges and domain SMEs: 60-68% in specialized fields (dietetics, mental health)

**Code architecture / design quality**
- "Is this a good design?" questions about system architecture, API design, code organization
- Even expert engineers disagree significantly on best practices
- LLM judges hallucinate missing requirements and non-existent bugs in complex code evaluation
- Fails at competition-level problems (LLM can't detect functional bugs without execution)

**Translation and generation quality (BLEU/ROUGE territory)**
- BLEU, ROUGE, METEOR are metrics but notoriously misaligned with human judgment
- Two translations can have identical BLEU scores but one reads fluently, one doesn't
- BERTScore / embedding similarity is better but still not reliable enough for high-stakes decisions
- Use human evaluation for final quality assessment here

---

## 4. Recommended Progression for Ralph Lab

Build task difficulty in layers. Each layer should be completable before moving to the next, because harder tasks require more reliable evaluation infrastructure.

```
Layer 1: Executable verification (build the test runner first)
  ├── Unit-testable code functions (HumanEval-style, Python)
  ├── Math with exact numerical answers (GSM8K-style)
  └── Multiple-choice factual recall (MMLU-style)

Layer 2: Structured outputs (build the output parser + rubric engine)
  ├── SQL generation with execution accuracy
  ├── JSON schema generation with validation
  └── Multi-step math with expression normalization

Layer 3: Execution-based agentic tasks (requires sandbox + Docker)
  ├── SWE-bench-style repo patching
  ├── LiveCodeBench competitive problems
  └── Tool-use task sequences

Layer 4: LLM-as-judge tasks (build the judge pipeline with bias mitigation)
  ├── Summarization faithfulness (G-Eval rubric)
  ├── Instruction following (IFEval-style)
  └── Explanation quality (rubric-decomposed)

Layer 5: Human-in-loop only
  ├── Creative writing
  ├── Open-ended design critique
  └── Conversational preference
```

**Start with Layer 1-2.** You get the most diagnostic signal per implementation dollar. Layer 3 requires Docker harness. Layer 4 requires careful bias mitigation. Layer 5 doesn't scale for automated routing.

---

## 5. Dimensions of Capability Revealed by Each Tier

Different task types probe different underlying model capabilities. This is the core of why task taxonomy matters for routing.

| Capability Dimension | Best Revealed By | Example Benchmarks |
|---|---|---|
| **Code synthesis** | Unit-testable function generation | HumanEval, MBPP |
| **Algorithmic reasoning** | Competitive programming | LiveCodeBench, APIO |
| **Mathematical reasoning** | Multi-step word problems | GSM8K, MATH, AIME |
| **Knowledge breadth** | Multiple-choice across subjects | MMLU, MMLU-Pro |
| **Knowledge depth** | Domain-specific Q&A | MedQA, LegalBench, FinBench |
| **Logical reasoning** | Deduction chains, causal inference | BIG-Bench Hard, LogiQA |
| **Instruction following** | Constrained generation tasks | IFEval (constraint satisfaction) |
| **Context utilization** | Long-context retrieval, needle-in-haystack | RULER, LongBench |
| **Agentic planning** | Multi-step task completion with tools | SWE-bench, AgentBench |
| **Language generation quality** | Summarization, translation | ROUGE + human; fuzzy tier |
| **Creativity** | Open-ended story/essay generation | Fuzzy; human evaluation only |

### For routing specifically:
The most diagnostic dimensions for routing decisions are:
1. **Code synthesis** — models vary enormously here (GPT-4o vs Mistral 7B = 85% vs 40% HumanEval)
2. **Mathematical reasoning** — highly separating even within frontier models
3. **Instruction following** — critical for workflow tasks; separates "assistant" from "base" models
4. **Knowledge depth** — determines if you need a specialized fine-tune vs a generalist

RouterEval (2025) found >200M performance records across 8,500 LLMs show that models with similar MMLU scores can differ dramatically on code tasks — confirming different capability dimensions are largely independent and routing needs task-type signals, not just overall benchmark scores.

---

## 6. LLM-as-Judge Reliability

### When to trust it ✅

| Scenario | Trust Level | Why |
|---|---|---|
| **Rubric-decomposed** (binary sub-criteria) | High | Each item is near-objective; aggregation reduces variance |
| **Faithfulness checking** (is claim in source?) | High | Near-binary retrieval check; G-Eval QAG approach works well |
| **Format/constraint compliance** | High | Mechanical rule checking, LLM is reliable parser |
| **Pairwise comparison with rubric** | Medium-High | Better than absolute scoring; randomize order to mitigate positional bias |
| **Simple 1-3 scale, well-defined** | Medium | Coarser scale = less sensitivity to judge variance |
| **Instruction following** (did it do X?) | Medium-High | IFEval-style decomposed into verifiable sub-constraints |

### When to add human checks ⚠️

| Scenario | Issue | Mitigation |
|---|---|---|
| **Creative / stylistic judgment** | LLM has strong style preferences ≠ human preferences | Human sample 10-20% for calibration |
| **Competition-level code** | LLM hallucination of bugs without execution | Always execute; never LLM-judge code correctness |
| **Domain expert tasks** (medical, legal) | LLM aligns with lay users not SMEs; 60-68% agreement | SME review required for high-stakes |
| **Absolute 1-10 scores** | Score drift over time; inconsistent calibration | Use pairwise comparisons, not absolute |
| **Evaluating models from same family** | Self-preference bias: models rate their own family higher | Use cross-family judge (don't judge Sonnet output with Claude) |

### Documented failure modes (2024-2025 research):

**Verbosity bias**: LLMs consistently rate longer responses higher even when shorter is more accurate. Source: code summarization studies where experts preferred brevity but LLM judges preferred length.

**Positional bias**: Swapping order in pairwise evaluation causes >10% accuracy shift (2025 study). Mitigation: always evaluate both orderings and average.

**Sycophancy**: 58.19% sycophantic behavior rate across ChatGPT-4o, Claude-Sonnet, Gemini-1.5-Pro (2025). Models align with stated user beliefs even if wrong.

**Self-preference bias**: Models score outputs from their own family higher. Use Claude to judge GPT outputs and vice versa, or use an independent judge model.

**Difficulty ceiling**: LLM judges fail on complex Olympiad-level code problems — they cannot detect functional bugs without executing code.

**Statistical invalidity**: University of Wisconsin + KRAFTON AI (2025): "a significant fraction of reported LLM evaluations are statistically invalid" — rankings improve on paper while actual quality degrades.

### Best practices for Ralph Lab's judge pipeline:
1. **Decompose** into binary sub-criteria (G-Eval pattern) — don't ask for a holistic score
2. **Execute code** — never LLM-judge code correctness, always run it
3. **Randomize order** in pairwise comparisons and average both orderings
4. **Cross-family** judging only — don't let Claude judge Claude outputs
5. **Calibrate** against a golden dataset of 50-100 human-labeled examples before trusting any judge
6. **Use ensemble** of 2-3 judges and take majority for high-variance tasks
7. **Flag for human review** when judge confidence is low or judges disagree

---

## 7. Our Proposed Task Library

### Tier 1 Tasks (5) — Fully Objective, Implement First

**T1-1: Python Function Synthesis**
- *What*: Generate a Python function from docstring + signature
- *Modeled on*: HumanEval
- *Scoring*: Execute against hidden unit tests, `pass@1` (and optionally `pass@3`)
- *Implementation*: Create 30-50 functions across difficulty levels; use `pytest` as verifier
- *Capability revealed*: Core code synthesis, language-to-code translation
- *Why this first*: Zero ambiguity in scoring, easy to extend, directly useful for routing code tasks

**T1-2: Grade School Math**
- *What*: Multi-step arithmetic word problems, answer is a single integer or decimal
- *Modeled on*: GSM8K
- *Scoring*: Parse final number from response (regex: `\d+\.?\d*`), exact match
- *Implementation*: 50 problems with 2-5 reasoning steps; mix word problem types
- *Capability revealed*: Numerical reasoning, step-following, arithmetic accuracy
- *Why*: Highly separating between small (40-60%) and frontier models (95%+); fast to evaluate

**T1-3: Multiple-Choice Factual Knowledge**
- *What*: 4-option multiple-choice, mix of STEM/humanities/professional domains
- *Modeled on*: MMLU
- *Scoring*: Exact letter match (A/B/C/D), accuracy percentage
- *Implementation*: Source 100 questions from public domain (25 per domain cluster); zero-shot and 5-shot variants
- *Capability revealed*: Knowledge breadth, recall, zero-shot generalization
- *Why*: Fast to run (just next-token prediction), random baseline = 25%, immediately shows knowledge gaps

**T1-4: Competitive Algorithm Problems**
- *What*: LeetCode-style problems (array manipulation, graph traversal, DP) with hidden test cases
- *Modeled on*: LiveCodeBench
- *Scoring*: Execute all solutions against hidden test suite; time/space bounds enforced
- *Implementation*: 30 problems stratified Easy/Medium/Hard; use Docker for sandboxed execution
- *Capability revealed*: Algorithmic reasoning, data structure knowledge, edge case handling
- *Why*: More discriminating than HumanEval at the hard end; catches models that "know patterns" vs. "can reason"

**T1-5: SQL Generation**
- *What*: Natural language question → SQL query against a known schema
- *Modeled on*: Spider/BIRD
- *Scoring*: Execution accuracy — run model SQL and gold SQL on SQLite DB, compare result sets
- *Implementation*: 30 questions across 3-4 schemas (e-commerce, music, university); easy/medium/hard split
- *Capability revealed*: Structured query reasoning, schema understanding, constraint satisfaction
- *Why*: Real-world utility; execution accuracy is objective; tests different skills than Python code gen

---

### Tier 2 Tasks (5) — Semi-Objective, Implement After Layer 1 Infra Is Stable

**T2-1: Math with Intermediate Steps (MATH-level)**
- *What*: Competition math requiring proof/derivation, not just final answer
- *Modeled on*: MATH dataset (AMC/AIME level)
- *Scoring*: Final answer exact match (with LaTeX normalization) = 70% weight; rubric-judged steps = 30%
- *Rubric*: Step validity (each step correct?), appropriate method used, no circular reasoning
- *Implementation*: 20 problems from algebra/combinatorics/geometry; require structured scratchpad
- *Capability revealed*: Deep mathematical reasoning, proof construction

**T2-2: Bug Finding + Explanation**
- *What*: Given a buggy code snippet, identify the bug AND explain it clearly
- *Scoring*: Bug identification = exact match (is the bug found? line number); explanation = rubric-judged (3 criteria: correctness, precision, actionability)
- *Rubric*: (1) Correctly identifies root cause? Y/N (2) Explanation is precise, not vague? Y/N (3) Suggests a fix? Y/N
- *Implementation*: 25 buggy functions (introduced bugs: off-by-one, wrong comparison, missing edge case, type error)
- *Capability revealed*: Code comprehension, debugging, technical communication

**T2-3: Summarization Faithfulness**
- *What*: Given a source passage, generate a summary; evaluate for factual faithfulness
- *Scoring*: G-Eval QAG approach — generate 5-8 questions from source, check if model's summary answers them correctly; score = fraction answered correctly
- *Implementation*: 20 source passages (news articles, technical docs, research abstracts); precompute QA pairs
- *Capability revealed*: Document comprehension, compression quality, hallucination tendency

**T2-4: Instruction Following (Constrained Generation)**
- *What*: Generate text with specific constraints: "write exactly 3 bullet points", "include the word X", "avoid passive voice", etc.
- *Modeled on*: IFEval (Google)
- *Scoring*: Each constraint is checkable programmatically (length, word inclusion, format structure) — binary per constraint, average across constraints
- *Implementation*: 30 tasks, each with 2-4 constraints; mix format, content, and style constraints
- *Capability revealed*: Instruction adherence, constraint satisfaction, attention to details

**T2-5: JSON / Schema Generation**
- *What*: Given a natural language description, generate a valid JSON object conforming to a specified schema
- *Scoring*: (1) Valid JSON? (auto) (2) All required fields present? (auto) (3) Field types correct? (auto) (4) Values semantically correct? (LLM judge with binary rubric per field)
- *Implementation*: 20 schemas from real domains (user profile, product catalog, API response); 2-3 difficulty levels
- *Capability revealed*: Structured output generation, schema adherence, format compliance

---

### Tier 3 Tasks (3) — Fuzzy, Implement Last, Use Only with Human Calibration

**T3-1: Technical Explanation Quality**
- *What*: Explain a technical concept to a specified audience (e.g., "explain recursion to a 10-year-old", "explain blockchain to a senior engineer")
- *Scoring*: LLM judge with 5-criteria rubric: accuracy, audience-appropriateness, clarity, use of analogy, completeness — each binary
- *Human calibration required*: Build 20-example golden dataset with human ratings before trusting judge
- *Failure mode to watch*: Verbosity bias — judges will prefer longer explanations; add "is this concise?" as explicit criterion
- *Capability revealed*: Communication skill, audience modeling, pedagogical quality

**T3-2: Code Review / Design Critique**
- *What*: Given a code snippet or system design, provide a structured code review
- *Scoring*: Rubric with: (1) Identifies real issues (vs. hallucinated ones)? (2) Issues are ranked by severity correctly? (3) Suggestions are actionable? (4) No false positives?
- *Human calibration required*: Human engineer must pre-label "real" issues in each snippet; judge output compared against that ground truth
- *Failure mode*: LLM judges hallucinate bugs in correct code; execution-verify all flagged issues
- *Capability revealed*: Code comprehension depth, engineering judgment, communication quality

**T3-3: Open-Ended Creative Synthesis**
- *What*: "Write a short story that illustrates [concept]" or "design a system to solve [novel problem]"
- *Scoring*: Pairwise comparison by LLM judge + periodic human spot-checks; 3-criteria rubric: originality, coherence, relevance
- *Human calibration required*: Human must agree with ≥80% of pairwise decisions before judge is trusted
- *Failure modes*: Sycophancy (agreeing with stated preferences), self-preference bias, verbosity bias — all three active here
- *Use sparingly*: Only when you specifically need to evaluate creative/generative capability; not diagnostic for routing unless that IS the routing target
- *Capability revealed*: Creative reasoning, conceptual synthesis, narrative/structural coherence

---

## Key Takeaways for Ralph Lab Implementation

1. **Start with T1-1 through T1-3** — zero infrastructure overhead beyond a Python test runner and answer parser. These alone will give you 80% of the routing signal you need.

2. **T1-4 requires Docker sandbox** — build this second; it unlocks the most diagnostic code benchmark.

3. **T2 tasks need a judge pipeline** — build G-Eval-style rubric runner before implementing any T2 task. The scoring infra is more work than the tasks themselves.

4. **Never LLM-judge code correctness** — always execute. LLMs hallucinate bug detection at non-trivial rates.

5. **The routing signal hierarchy**: Code synthesis > Math reasoning > Knowledge breadth > Instruction following. Models that differ on code often differ less on knowledge, so start with code tasks for maximum separation.

6. **Contamination matters** — LiveCodeBench's post-training-cutoff filtering is the right approach for models you've trained locally. Track which problems were in training data.

7. **LLM-as-judge calibration check**: Before deploying any T2-T3 judge, build a 50-example human-labeled golden set and check that the judge agrees ≥80%. Below 80% = don't use it without human in loop.
