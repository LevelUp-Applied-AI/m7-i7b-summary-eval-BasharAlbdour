# Summarize-then-QA — Trade-Off Analysis Memo


## 1. Test Set Design

- Total questions: 20
- Article types chosen: 15 articles all eceeding 384 tokens ranging from 675-700 tokens , topics range across tech/internet (NEWS_0144, NEWS_0368, NEWS_0337, NEWS_0628, NEWS_0007, NEWS_0103, NEWS_0834), tech/software (NEWS_0222, NEWS_0526), and entertainment (NEWS_1005, NEWS_0422, NEWS_0147, NEWS_0559)

- Question types: 
    -factual/numerical : 8 [Q04, Q06, Q07, Q09, Q12, Q13, Q15, Q17]
    -entity attribution: 4 [Q01, Q10, Q14, Q18]
    -casual/explanatory: 4 [Q02, Q05, Q16, Q20]
    -deeply into docyment "answer is after the half of the document": 5 [Q03, Q07, Q11, Q15, Q19]
- Why these choices: 
    All 15 articles go beyond 384 tokens, which means Strategy A requires chunking and Strategy B relies on lossy summarization. The question set was intentionally designed to include factual, causal, and deep-document prompts. Short-answer factual questions (Q01, Q10, Q14) evaluate whether chunking can retrieve the correct section, while causal questions (Q05, Q16) examine whether the summarization process retains the underlying reasoning. Deep-document questions (Q11, Q19) present the greatest challenge for chunking because the relevant answer may appear near the end of the article, where it can be buried inside a lower-ranked chunk filled with unrelated material

## 2. Strategy A Results — QA on the Full Article (with Chunking)

- Aggregate EM: 0.5 ; Aggregate F1: 0.5983
- Where Strategy A wins:
    Strategy A produced exact answers for 10 out of 20 questions. Q01 (Radio Sud), Q03 (parallel reporting), and Q19 (more than £400,000) were all located beyond the midpoint of their respective articles, and the 64-token overlap between chunks helped retain those passages across window boundaries. Q08 (advertising and subscription revenues) and Q20 (simpler, more transparent options are needed) involved longer causal responses that were handled effectively because the model had access to the full article context
- Where Strategy A loses: 
    -Q04 returned "a few years ago" instead of "90 minutes" — the chunk containing the outage sentence also contained a reference to blogs taking off "a few years ago", and that phrase scored higher than the outage duration. Q13 returned "$2,095" instead of "$120" — both figures appear in the same sentence comparing Defcon and Black Hat fees, and the model selected the larger number. Q12 returned "72,000" instead of "nearly 3,200" — the article contains two different statistics in close proximity (72,000 Internet fraud complaints and 3,200 account hijacking cases) and chunking placed both in the same window, letting the wrong figure dominate.


## 3. Strategy B Results — QA on the Summary

- Aggregate EM: 0.05 ; Aggregate F1: 0.1891
- Where Strategy B wins: 
    Strategy B only achieved one exact match — Q14 (EpiSurveyor), because the summarizer named EpiSurveyor explicitly in its opening sentence. Two questions showed meaningful partial credit: Q08 scored F1=0.6667 because the summary preserved the advertising revenue theme even without exact phrasing, and Q17 scored F1=0.5 because the summary retained the number "60" even though it dropped the qualifier "more than", giving token overlap with the gold "more than 60"
- Where Strategy B loses: 
    Q01, Q03, Q06, Q10, Q11, Q15, Q19, Q20 all scored F1=0.0 — the summarizer dropped the specific evidence each question required entirely. Q15 is the clearest failure: the Zambia vaccine stockpile figure was dropped and Strategy B returned "Kenya proved it in 2007" instead. Q04 failed because the 90-minute outage duration never appeared in the summary at all. Q13 failed because conference fee comparisons are never summary-worthy content

## 4. Faithfulness Analysis (Strategy B)

**Q15 — vaccine stockpile detail lost in summarization**

> Article (excerpt): 
    "Ibrahim credits the technology with saving Zambians who were threatened by a frightening outbreak of measles in 2007. The government didn't know that vaccine supplies were low, he said. Using EpiSurveyor, health care workers discovered that 60 percent of their vaccine stockpiles in remote areas were missing."
>
> Summary: 
     Cell phone technology is helping developing nations prepare for disease threats . Kenyan health workers use EpiSurveyor for the first time nationwide during this year's children's health week . Kenya proved it in 2007, when the East African nation suffered its first case of polio virus in more than 20 years
>
> Question: 
    What percentage of vaccine stockpiles in remote Zambian areas were found to be missing?
> Strategy B prediction: 
    Kenya proved it in 2007
> Gold: 
    60 percent
>
> What was lost in summarization: 
    the summarizer compressed the article around the Kenya/polio storyline — the lead narrative — and dropped the Zambia measles case and the 60 percent figure entirely. The QA model had no evidence to work with and fell back on the only date-adjacent phrase in the summary, producing a factually unrelated answer

## 5. Recommendation

Specify quantitative thresholds for when to use each strategy. Anchor in your measured numbers.

| Use Strategy A when… | Use Strategy B when… |
|---|---|
| Article is 400–2,000 tokens AND the question targets a specific fact, statistic, named entity, or causal explanation whose location in the article is unknown | Article exceeds 2,000 tokens AND the question is high-level or top-of-document — asking about the article's main subject, central claim, or leading named entity |

Justification:
Across our 20-question test set (all articles 677–700 tokens), Strategy A achieved EM=0.50 and F1=0.5983 while Strategy B collapsed to EM=0.05 and F1=0.1891 — a 10× EM gap. The summarizer consistently dropped specific figures, secondary-paragraph entities, and causal chains, making Strategy B unreliable for extractive QA at this article length. Strategy B is only defensible when the answer is the kind of high-level information a summarizer is designed to preserve, and only when article length is large enough that the compute savings justify the faithfulness risk
