# Citation Verification Report — Ralph Lab Paper
_Run: 2026-04-01 by Archie_

---

## Summary
7/8 citations verified ✅ | 2 warnings ⚠️ | 0 errors ❌

---

## Citation Checks

### [1] Chen et al. 2021 — HumanEval
- **Status:** ✅
- **Verified:** arXiv:2107.03374 confirmed. Title exact: "Evaluating Large Language Models Trained on Code." First author is **Mark Chen** (OpenAI); "Chen, M., et al." correctly identifies him. Paper introduces Codex and the HumanEval benchmark. Year: 2021 ✅
- **Issues:** None. Note: The paper has ~50+ authors; "et al." is standard and appropriate.
- **Correct citation:** `Chen, M., et al. (2021). Evaluating Large Language Models Trained on Code. arXiv:2107.03374.` — as written ✅

---

### [2] Chen et al. 2023 — FrugalGPT
- **Status:** ✅
- **Verified:** arXiv:2305.05176 confirmed. Title exact. Authors: **Lingjiao Chen**, Matei Zaharia, James Zou. "Chen, L., et al." correctly distinguishes from Mark Chen (2021). Year: 2023 ✅
- **Issues:** None. Both "Chen" citations are correctly disambiguated by initial in the References section (M. vs L.).
- **Correct citation:** `Chen, L., et al. (2023). FrugalGPT: How to Use Large Language Models While Reducing Cost and Improving Performance. arXiv:2305.05176.` — as written ✅

---

### [3] Feurer et al. 2015 — AutoML / auto-sklearn
- **Status:** ✅
- **Verified:** Title exact: "Efficient and Robust Automated Machine Learning." Presented at NeurIPS 2015. Authors: Matthias Feurer, Aaron Klein, Katharina Eggensperger, Jost Springenberg, Manuel Blum, Frank Hutter. "Feurer, M., et al." correctly identifies first author. ✅
- **Issues:** None.
- **Correct citation:** `Feurer, M., et al. (2015). Efficient and Robust Automated Machine Learning. NeurIPS 2015.` — as written ✅

---

### [4] Jiang et al. 2023 — LLM-Blender
- **Status:** ✅
- **Verified:** Title exact: "LLM-Blender: Ensembling Large Language Models with Pairwise Ranking and Generative Fusion." Published at ACL 2023. Authors: **Dongfu Jiang**, Xiang Ren, Bill Yuchen Lin. "Jiang, D., et al." correctly identifies first author. ✅
- **Issues:** None.
- **Correct citation:** `Jiang, D., et al. (2023). LLM-Blender: Ensembling Large Language Models with Pairwise Ranking and Generative Fusion. ACL 2023.` — as written ✅

---

### [5] Jimenez et al. 2023 — SWE-bench
- **Status:** ✅
- **Verified:** arXiv:2310.06770 confirmed. Title exact: "SWE-bench: Can Language Models Resolve Real-World GitHub Issues?" Authors: **Carlos E. Jimenez**, John Yang, Alexander Wettig, Shunyu Yao, Kexin Pei, Ofir Press, Karthik Narasimhan. "Jimenez, C., et al." correct. Year: 2023 ✅
- **Issues:** None. Minor note: the arXiv title capitalises "Real-World" and the paper writes "Real-world" — both forms are in circulation; not a material error.
- **Correct citation:** `Jimenez, C., et al. (2023). SWE-bench: Can Language Models Resolve Real-world Github Issues? arXiv:2310.06770.` — as written ✅

---

### [6] Li et al. 2023 — AlpacaEval
- **Status:** ✅
- **Verified:** AlpacaEval GitHub confirmed at `github.com/tatsu-lab/alpaca_eval`. Lead contributor: **Xuechen Li** (Stanford), with Tianyi Zhang, Yann Dubois, Rohan Taori, Ishaan Gulrajani, Carlos Guestrin, Percy Liang, Tatsunori B. Hashimoto, Jimmy Ba. "Li, X., et al." correct. Year: 2023 ✅
- **Issues:** No associated canonical arXiv paper — AlpacaEval is a software/framework release cited as GitHub. This is the correct citation format for it.
- **Correct citation:** `Li, X., et al. (2023). AlpacaEval: An Automatic Evaluator of Instruction-following Models. GitHub.` — as written ✅

---

### [7] Liu et al. 2023 — AgentBench
- **Status:** ✅
- **Verified:** arXiv:2308.03688 confirmed. Title exact: "AgentBench: Evaluating LLMs as Agents." First author: **Xiao Liu** (Tsinghua). "Liu, X., et al." correct. Year: 2023 ✅
- **Issues:** None. Paper has a large author list (22 authors); et al. appropriate.
- **Correct citation:** `Liu, X., et al. (2023). AgentBench: Evaluating LLMs as Agents. arXiv:2308.03688.` — as written ✅

---

### [8] Ong et al. 2024 — RouteLLM
- **Status:** ✅
- **Verified:** arXiv:2406.18665 confirmed. Title exact: "RouteLLM: Learning to Route LLMs with Preference Data." Authors: **Isaac Ong**, Amjad Almahairi, Vincent Wu, Wei-Lin Chiang, Tianhao Wu, Joseph E. Gonzalez, M Waleed Kadous, Ion Stoica. "Ong, I., et al." correct. Year: 2024 ✅
- **Issues:** None on the citation itself. See in-body claim check below for a nuance in characterisation.
- **Correct citation:** `Ong, I., et al. (2024). RouteLLM: Learning to Route LLMs with Preference Data. arXiv:2406.18665.` — as written ✅

---

## In-Body Claim Checks

### FrugalGPT cost reduction claim
- **Status:** ✅
- **Source says:** "FrugalGPT can match the performance of the best individual LLM (e.g. GPT-4) with up to 98% cost reduction or improve the accuracy over GPT-4 by 4% with the same cost." (Abstract, arXiv:2305.05176)
- **Our claim:** "FrugalGPT [Chen et al., 2023] demonstrates that selecting among LLM APIs based on query difficulty can reduce cost by up to 98% while matching GPT-4 quality." (Section 2)
- **Verdict:** ✅ **Accurate.** The 98% cost reduction figure is stated verbatim in the source abstract. The characterisation of the mechanism ("selecting among LLM APIs based on query difficulty") is a reasonable description of LLM cascade — the paper frames it as selecting which LLM combination to use per query, which is effectively difficulty-sensitive routing.

---

### LLM-Blender pairwise ranking / generative fusion claim
- **Status:** ✅
- **Source says:** Full title is "LLM-Blender: Ensembling Large Language Models with **Pairwise Ranking** and **Generative Fusion**" (ACL 2023)
- **Our claim:** "LLM-Blender [Jiang et al., 2023] introduces pair-wise ranking and generative fusion across multiple models." (Section 2)
- **Verdict:** ✅ **Accurate.** Both concepts ("pairwise ranking" and "generative fusion") are named in the paper title itself. The body characterisation matches precisely.

---

### RouteLLM routing mechanism claim
- **Status:** ⚠️
- **Source says:** "we propose several efficient router models that dynamically select between a **stronger and a weaker LLM** during inference… We develop a training framework for these routers leveraging **human preference data** and data augmentation techniques." The abstract describes cost reduction of "over 2 times in certain cases" — not a large fraction. (arXiv:2406.18665)
- **Our claim:** "RouteLLM [Ong et al., 2024] trains a router to direct queries to strong or weak models based on **predicted difficulty**." (Section 2)
- **Verdict:** ⚠️ **Slight imprecision.** The RouteLLM router is trained on _human preference data_, not "predicted difficulty" per se. The routing signal is learned from preference data (a-la RLHF training signal), not an explicit difficulty predictor. In practice the router does learn to route harder queries to the stronger model, but the mechanism is preference-data-driven, not difficulty-prediction-driven. The description is correct in spirit but the phrase "based on predicted difficulty" is a minor simplification not directly supported by the paper's framing. The paper also does not claim as large a cost reduction as FrugalGPT — it reports "over 2 times" cost reduction in some cases, not 98%.
- **Suggested correction:** "RouteLLM [Ong et al., 2024] trains a router using human preference data to dynamically direct queries to stronger or weaker LLMs, balancing cost and quality."

---

### "Karpathy" author name in Discussion
- **Status:** ✅ (not present — no issue)
- **Verified:** Searched the full current draft (`paper-full-draft.md`) — "Karpathy" does not appear anywhere in the document. No name-accuracy issue to flag in the current version. If this name appeared in a prior draft, it has been removed.
- **Verdict:** N/A for current draft.

---

### SWE-bench characterisation (additional observation)
- **Status:** ⚠️
- **Source says:** SWE-bench evaluates models on resolving **real-world GitHub issues** from actual open-source repositories — not "standardised problems" in the traditional sense (e.g., LeetCode-style tasks). Tasks are drawn from real PRs and bug reports.
- **Our claim:** "HumanEval [Chen et al., 2021] and SWE-bench [Jimenez et al., 2023] evaluate code generation quality on standardised problems." (Section 2)
- **Verdict:** ⚠️ **Mildly imprecise for SWE-bench.** HumanEval does use "standardised problems" (docstring-to-function generation). SWE-bench uses real GitHub issues, which are not standardised in the same sense — they're environment-specific, require repository context, and test end-to-end patch generation. The grouping is defensible in a sentence that's not the primary focus, but "standardised problems" slightly undersells what SWE-bench does. Low priority to fix.
- **Suggested correction:** "HumanEval [Chen et al., 2021] evaluates code generation on standardised docstring-to-function problems; SWE-bench [Jimenez et al., 2023] evaluates patch generation on real-world GitHub issues."

---

## Recommended Corrections

1. **[RouteLLM in-body claim — Section 2, moderate priority]** Revise the RouteLLM characterisation from "based on predicted difficulty" to accurately reflect that routing is learned from human preference data:
   > _Current:_ "RouteLLM [Ong et al., 2024] trains a router to direct queries to strong or weak models based on predicted difficulty."
   > _Suggested:_ "RouteLLM [Ong et al., 2024] trains a router using human preference data to dynamically route queries to stronger or weaker LLMs, optimising the cost–quality tradeoff."

2. **[SWE-bench characterisation — Section 2, low priority]** The phrase "standardised problems" is accurate for HumanEval but slightly misleading for SWE-bench. Consider splitting the sentence:
   > _Current:_ "HumanEval [Chen et al., 2021] and SWE-bench [Jimenez et al., 2023] evaluate code generation quality on standardised problems."
   > _Suggested:_ "HumanEval [Chen et al., 2021] evaluates code generation on standardised docstring-to-function problems; SWE-bench [Jimenez et al., 2023] evaluates patch generation on real GitHub issues drawn from production repositories."

3. **[No corrections required]** All 8 Reference section entries are correct: titles, arXiv IDs, venues, years, and first-author initials are all accurate as written. The two "Chen et al." entries are correctly disambiguated by initial (M. vs L.).

4. **[AI attribution — see below]** Consider adding acknowledgement text for AI writing assistance per current arXiv norms. Flag for Nissan's decision (see section below).

---

## AI Attribution Note

**arXiv 2025–2026 norm:** Disclosure of AI writing assistance in the acknowledgements section is increasingly standard for arXiv submissions. Multiple arXiv moderator guidelines and editorial policies now encourage (and in some venues require) this disclosure.

**Recommended acknowledgement text:**
> "Portions of this manuscript were drafted with AI writing assistance and reviewed and revised by the author."

**Flag for Nissan's decision.** This is the author's call — the recommendation is to include it given the current norm trajectory for empirical ML papers on arXiv. It does not affect scientific validity; it signals transparency consistent with community standards.

---

_Report generated by Archie — 2026-04-01_
_Source draft: `/Users/loki/projects/ralph-lab/docs/paper-full-draft.md`_
_References verified: 8/8 — all arXiv IDs and venues confirmed against live sources_
