"""
Module 7 Week B — Thursday Stretch (Honors): Summarize-then-QA.

Composes the Integration 7B summarizer with the Lab 7B QA pipeline. You will
need the QA pipeline + EM/F1 functions from your Lab 7B `lab.py` — copy them
into `qa_utils.py` here, or import them via a path stub (see TODO below).

Implement the four TODO functions; see the stretch page for full task description.
"""

import json
import os
import sys

import pandas as pd

# Import the integration's summarizer functions
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
import summarize  # noqa: E402

# QA pipeline + EM/F1 functions are NOT in this Integration 7B repo. Copy them
# from your Lab 7B `lab.py` into `stretch/thursday/qa_utils.py` so this script
# can import them. The autograder verifies these functions are callable; do not
# proceed without them.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
try:
    import qa_utils  # noqa: E402  (provides build_qa_pipeline, predict_one, exact_match, token_f1, normalize_answer, get_qa_model_name)
except ImportError as e:
    raise ImportError(
        "qa_utils.py not found. Copy build_qa_pipeline, predict_one, exact_match, "
        "token_f1, normalize_answer, and get_qa_model_name from your Lab 7B lab.py "
        "into stretch/thursday/qa_utils.py."
    ) from e


def qa_full_article(qa, question: str, article: str, max_chunk: int = 384) -> str:
    """
    Run QA over the full article, chunking with overlap when it exceeds max_chunk tokens.

    Returns the answer span from the highest-scoring chunk.
    """
    # TODO: token-count the article (use a tokenizer or a rough word count); if it fits, call qa once and return predict_one's answer
    # TODO: if it exceeds max_chunk, split into overlapping windows (e.g., 384-token windows with 64-token overlap)
    # TODO: call qa on each window; track the pipeline's score per window
    # TODO: return the answer string from the highest-scoring window
    words = article.split()

    if len(words) <= max_chunk:
        return qa_utils.predict_one(qa, question, article)

    overlap = 64
    step = max_chunk - overlap
    best_answer = ""
    best_score = -1.0

    start = 0
    while start < len(words):
        end = min(start + max_chunk, len(words))
        chunk = " ".join(words[start:end])
        result = qa(question=question, context=chunk)
        if result["score"] > best_score:
            best_score = result["score"]
            best_answer = result["answer"]
        if end == len(words):
            break
        start += step

    return best_answer

def qa_via_summary(qa, summ, question: str, article: str, max_summary_length: int = 120) -> str:
    """
    Summarize the article first, then run QA on the summary.

    Returns the answer string. Uses Integration 7B's summarize_one (do_sample=False, num_beams=4).
    """
    # TODO: summarize the article using summarize.summarize_one with the given max_summary_length
    # TODO: run QA on the summary using qa_utils.predict_one
    # TODO: return the answer string
    summary = summarize.summarize_one(summ, article, max_length=max_summary_length)
    return qa_utils.predict_one(qa, question, summary)

def evaluate_strategies(qa, summ, test_set: pd.DataFrame, articles_df: pd.DataFrame) -> dict:
    """
    Run both strategies on every row of the test set; compute per-strategy EM/F1.

    Returns:
        {
          "strategy_a": {"em": float, "f1": float, "n": int},
          "strategy_b": {"em": float, "f1": float, "n": int},
          "predictions": [
            {qid, question, strategy_a_pred, strategy_b_pred, gold_answer,
             strategy_a_em, strategy_a_f1, strategy_b_em, strategy_b_f1},
            ...
          ],
        }
    """
    # TODO: for each test_set row, look up the article in articles_df by article_id
    # TODO: call qa_full_article (Strategy A) and qa_via_summary (Strategy B); record predictions
    # TODO: compute EM + F1 for each strategy via qa_utils.exact_match / qa_utils.token_f1
    # TODO: aggregate per-strategy means; return the combined dict
    article_lookup = articles_df.set_index("article_id")["text"].to_dict()
    predictions = []
    a_em_scores, a_f1_scores = [], []
    b_em_scores, b_f1_scores = [], []

    for _, row in test_set.iterrows():
        article = article_lookup.get(row["article_id"], "")
        gold = str(row["gold_answer"])

        pred_a = qa_full_article(qa, row["question"], article)
        pred_b = qa_via_summary(qa, summ, row["question"], article)

        a_em = qa_utils.exact_match(pred_a, gold)
        a_f1 = qa_utils.token_f1(pred_a, gold)
        b_em = qa_utils.exact_match(pred_b, gold)
        b_f1 = qa_utils.token_f1(pred_b, gold)

        a_em_scores.append(a_em)
        a_f1_scores.append(a_f1)
        b_em_scores.append(b_em)
        b_f1_scores.append(b_f1)

        predictions.append({
            "qid": row["qid"],
            "question": row["question"],
            "strategy_a_pred": pred_a,
            "strategy_b_pred": pred_b,
            "gold_answer": gold,
            "strategy_a_em": a_em,
            "strategy_a_f1": round(a_f1, 4),
            "strategy_b_em": b_em,
            "strategy_b_f1": round(b_f1, 4),
        })

    n = len(predictions)
    return {
        "strategy_a": {"em": sum(a_em_scores) / n, "f1": sum(a_f1_scores) / n, "n": n},
        "strategy_b": {"em": sum(b_em_scores) / n, "f1": sum(b_f1_scores) / n, "n": n},
        "predictions": predictions,
    }

def main() -> None:
    """Load test set + articles, build pipelines, run both strategies, write artifacts."""
    test_set = pd.read_csv("stretch/thursday/qa_test_set.csv").dropna(subset=["qid"])
    articles_df = pd.read_csv("data/tech_news_articles.csv")

    qa = qa_utils.build_qa_pipeline(qa_utils.get_qa_model_name())
    summ = summarize.build_summarizer(summarize.get_summarizer_model_name())

    result = evaluate_strategies(qa, summ, test_set, articles_df)

    pred_df = pd.DataFrame(result["predictions"])
    pred_df.to_csv("stretch/thursday/compose_predictions.csv", index=False)

    metrics = {
        "strategy_a": result["strategy_a"],
        "strategy_b": result["strategy_b"],
        "qa_model": qa_utils.get_qa_model_name(),
        "summarizer_model": summarize.get_summarizer_model_name(),
    }
    with open("stretch/thursday/compose_metrics.json", "w") as f:
        json.dump(metrics, f, indent=2)

    print(f"Strategy A (full-article QA) — EM={result['strategy_a']['em']:.4f}, F1={result['strategy_a']['f1']:.4f}")
    print(f"Strategy B (summarize-then-QA) — EM={result['strategy_b']['em']:.4f}, F1={result['strategy_b']['f1']:.4f}")


if __name__ == "__main__":
    main()
