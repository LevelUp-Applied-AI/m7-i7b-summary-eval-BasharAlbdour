# Module 7 Integrated Evaluation Report — Fine-Tuning vs. Pre-Trained Inference

> The Module 7 deliverable. Synthesizes Lab 7A (fine-tuning), Integration 7A (domain shift), Lab 7B (QA), and Integration 7B (summarization).
>

---

## 1. Comparison Table

Paste your numbers from `metrics.json` (Lab 7A), `qa_metrics.json` (Lab 7B), and `summary_metrics.json` (this integration). The TA cross-checks that these match your submitted files.

| Task | Approach | Model | Training cost | Inference cost | Quality metric | Value |
|---|---|---|---|---|---|---|
| Sentiment classification (Lab 7A) | Fine-tuning | DistilBERT | ~30 min CPU + 3K labels | ~50 ms / example | Macro-F1 | 0.641 |
| Domain transfer (Integration 7A) | Fine-tuned model out-of-domain | DistilBERT (same) | already trained | ~50 ms / example | Domain-shift judgment | Poor — mean confidence 0.577, 66.6% of predictions below 0.6; model skews heavily negative/neutral on news prose |
| Extractive QA (Lab 7B) | Pre-trained inference | distilbert-base-cased-distilled-squad | 0 | ~50 ms / example | EM / token-F1 | EM: 0.344 / F1: 0.461 |
| Summarization (Integration 7B) | Pre-trained inference | sshleifer/distilbart-cnn-6-6 | 0 | ~3 sec / example | ROUGE-1 / 2 / L F1 | 0.368 / 0.158 / 0.266 |

## 2. Findings

3–5 bullet points characterizing what each approach excels at and where it breaks. Tied to your specific numbers.

- **Fine-tuning delivers the strongest task-specific signal when the domain matches.** The DistilBERT classifier reached a macro-F1 of 0.64 on app-review sentiment, with positive and negative classes scoring above 0.71 F1 each. The neutral class was the weak point at 0.50 F1, reflecting the ambiguity of neutral phrasing in short consumer reviews
- **Domain shift causes severe calibration breakdown, not just accuracy loss.** When the same fine-tuned classifier was applied to 1,033 tech/entertainment news articles, mean predicted confidence dropped to 0.577 and 66.6% of predictions fell below 0.6. Only 2.4% of predictions exceeded 0.9 confidence — a stark contrast to the model's behavior on in-domain data. The model skewed heavily toward negative (37.6%) and neutral (48.1%), assigning positive to only 14.3% of articles, driven by surface-level keyword matching rather than genuine sentiment reasoning
- **Pre-trained QA achieves moderate performance with zero training cost but struggles on exact match.** The distilbert-base-cased-distilled-squad model scored 0.34 EM and 0.46 token-F1 on the 1,000-question tech-news QA set. The 12-point gap between EM and F1 indicates the model often identifies the right answer region but includes extra tokens — a span boundary problem typical of extractive QA on unseen domains
- **Pre-trained summarization produces readable, largely faithful output but ROUGE scores reflect a modest ceiling.** ROUGE-1 of 0.37, ROUGE-2 of 0.16, and ROUGE-L of 0.27 on 120 articles indicate moderate lexical overlap with the reference summaries. The low ROUGE-2 (0.16) reveals that exact bigram overlap with editor-authored CNN/DailyMail reference summaries is limited — the model paraphrases rather than reproducing journalistic phrasing verbatim
- **The cost asymmetry between fine-tuning and pre-trained inference is large.** Fine-tuning required labeled data and ~30 minutes of compute; the QA and summarization models required neither. For domains where labeled data is scarce or expensive, pre-trained inference is the practical baseline even at the cost of lower task-specific performance relative to fine-tuned systems

## 3. Faithfulness Check

Three summaries were selected from `summary_predictions.csv` — one high-ROUGE, one moderately high-ROUGE, and one low-ROUGE — to assess whether ROUGE scores correspond to actual faithfulness. The categories are chosen to span the quality range of the corpus rather than to represent mathematically strict thirds.
 
### Example A — High ROUGE (NEWS_0118, ROUGE-1: 0.66, ROUGE-2: 0.45, ROUGE-L: 0.60)
 
> **Article excerpt:** "John Mayer has suffered from a granuloma, a small area of tissue inflammation next to his vocal cords... His soon-to-be-released album 'Born and Raised' also will be delayed."
>
> **Predicted summary:** "John Mayer has suffered from a granuloma, a small area of tissue inflammation in the lungs. The singer and songwriter said he had undergone months of monitoring. His soon-to-be-released album 'Born and Raised' also will be delayed."
>
> **ROUGE-1:** 0.66; **ROUGE-2:** 0.45; **ROUGE-L:** 0.60
>
> **Faithful?** Mostly yes, with one factual error. The article states the granuloma is "next to his vocal cords"; the predicted summary says "in the lungs." This is a hallucination — a clinically distinct location introduced by the model. ROUGE does not catch this because the surrounding words ("granuloma," "tissue inflammation") are shared. This is the canonical high-ROUGE hallucination case: strong lexical overlap masks a fabricated medical detail.
 
### Example B — Moderately High ROUGE (NEWS_0055, ROUGE-1: 0.58, ROUGE-2: 0.47, ROUGE-L: 0.50)
 
> **Article excerpt:** "'Race to Witch Mountain' won the weekend box office in fine fashion, grossing $25 million... That's the second best opening ever for a movie fronted by Dwayne Johnson alone. 'Watchmen' dropped a hefty 67 percent from its big opening last weekend to gross $18.1 million."
>
> **Predicted summary:** "'Race to Witch Mountain' won the weekend box office in fine fashion, grossing $25 million. That's the second best opening ever for a movie fronted by Dwayne Johnson alone. 'Watchmen' dropped a hefty 67 percent from its big opening last weekend to gross $18.1 million."
>
> **ROUGE-1:** 0.58; **ROUGE-2:** 0.47; **ROUGE-L:** 0.50
>
> **Faithful?** Yes. The predicted summary reproduces the article's key facts accurately: the box office winner, the gross, the Dwayne Johnson ranking context, and the Watchmen drop. The moderately high ROUGE score here reflects that the reference summary was phrased differently, not that the prediction is wrong. This is a case where ROUGE undervalues a faithful, accurate summary because the reference editor chose different wording.
 
### Example C — Low ROUGE (NEWS_0042, ROUGE-1: 0.13, ROUGE-2: 0.00, ROUGE-L: 0.08)
 
> **Article excerpt:** "One high-profile film producer has fired hundreds of personal assistants. Naomi Campbell's treatment of her employees has landed her in court. And would you really want to answer to Simon Cowell or Al Capone?"
>
> **Predicted summary:** "New grads are looking for jobs near their college or hometowns. Indianapolis, Philadelphia and Cincinnati are the top cities for new grads. The list is based on the ranking of the top U.S. cities with the highest concentration of young adults."
>
> **ROUGE-1:** 0.13; **ROUGE-2:** 0.00; **ROUGE-L:** 0.08
>
> **Faithful?** No — this is a complete failure. The article is about celebrity employers treating staff badly; the predicted summary describes a graduate job-market ranking article. The model appears to have latched onto a different portion of the input or confounded article boundaries. ROUGE correctly signals near-zero quality here (ROUGE-2 = 0.00), and this is one of the rare cases where a low ROUGE score accurately reflects a fully unfaithful, off-topic summary.
 

## 4. Production Decision Matrix

For each scenario, recommend fine-tuning or pre-trained inference. **Justify with one specific sentence tied to your measured numbers.**

| Scenario | Recommendation | Justification |
|---|---|---|
| Real-time app store review triage dashboard for a product team | **Fine-tune** | The Lab 7A classifier achieved 0.71 F1 on positive and negative classes in the matched app-review domain; a product team needs reliable sentiment signal, and the 0.64 macro-F1 in-domain is actionable where the 0.577 mean confidence out-of-domain is not. |
| Daily tech / entertainment news summary digest for an internal newsroom | **Pre-trained inference** | The distilbart-cnn-6-6 model was trained on CNN/DailyMail news — the same genre as the evaluation corpus — and achieved ROUGE-1 of 0.37 with zero training cost; for a low-stakes internal digest, that quality is sufficient and no labeled summarization data is needed to reach it. |
| Domain-expert QA on legal contracts | **Fine-tune** | The pre-trained QA model scored only 0.34 EM on tech news, a domain far closer to its training distribution than legal contracts; legal text uses highly specialized terminology and answer spans that a general squad-trained model will miss, making fine-tuning on contract QA pairs the only path to production-quality EM. |

## 5. What You Would Do Differently

If a labeled summarization dataset were available for the tech and entertainment news domain, the highest-value investment would be fine-tuning the distilbart-cnn-6-6 model on those labeled pairs rather than relying on the CNN/DailyMail pre-trained weights. The faithfulness check in Section 3 revealed that the model's primary failure mode is not fluency — the summaries read naturally — but factual hallucination of domain-specific details, as seen in the NEWS_0118 granuloma example where "next to his vocal cords" became "in the lungs." A fine-tuned model trained on in-domain article-summary pairs would learn the specific vocabulary and entity types of tech and entertainment journalism, reducing the rate of hallucinated details. Beyond fine-tuning, a secondary investment in a faithfulness classifier — a model trained to score whether each sentence in a predicted summary is entailed by the source article — would allow filtering or flagging of outputs like the NEWS_0042 failure before they reach a reader. That combination of fine-tuned generation and faithfulness post-filtering would address the two distinct failure modes the current evaluation exposed: domain vocabulary mismatch and hallucination under high ROUGE scores

## 6. Limits of the Evaluation

The most consequential limit of this evaluation is that ROUGE does not measure faithfulness, and the faithfulness check in Section 3 covered only three of 120 summaries. The NEWS_0118 example demonstrated that a summary can score ROUGE-1 of 0.66 while containing a factually incorrect medical claim; the remaining 117 summaries were not audited, meaning the true hallucination rate of the model on this corpus is unknown. For the newsroom production scenario in Section 4 — where readers act on summary content — this is the limit that matters most: a ROUGE-1 of 0.37 says nothing about whether the matched unigrams are the ones carrying factual claims or merely function words. The second important limit is that all inference cost figures are single-request measurements on CPU with no concurrency. The ~3 seconds per summary for distilbart-cnn-6-6 and ~50 ms per example for the DistilBERT classifier were measured under idle conditions; under realistic production load with batched requests or multiple concurrent users, latency could degrade substantially, and the relative cost ordering between models might shift depending on batching efficiency and hardware

---

<!--
Section 7 below is **optional** — only required if you complete one or more challenge tiers (see the integration's learner guide → "Challenge Extensions").
- Tier 1 — Cross-Modal Speech-to-Text → fill in Section 7.1
- Tier 3 — Summarizer Pareto Frontier → fill in Section 7.2
- Tier 2 — Faithfulness Audit at Scale → rewrites Section 3 above (does NOT add to Section 7)
Delete this Section 7 block if you are not completing any challenge tier.
-->

## 7. Challenge Extensions (optional)

### 7.1 — Cross-Modal Observation (Tier 1, if completed)

_(your paragraph + 3-clip "what the model heard wrong" table; also add a new row to the Section 1 comparison table using your corpus WER from `asr_metrics.json`)_

### 7.2 — Multi-Model Production Selection (Tier 3, if completed)

_(your Pareto-plot embed or precise prose description + per-scenario model recommendations grounded in measured ROUGE-L / latency from `model_comparison.csv`)_
