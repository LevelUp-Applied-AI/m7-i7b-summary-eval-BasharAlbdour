import pandas as pd


DATA_PATH = "data/tech_news_articles.csv"
OUTPUT_PATH = "stretch/thursday/selected_long_articles.csv"

MAX_QA_TOKENS = 384


def main():
    # Load dataset
    df = pd.read_csv(DATA_PATH)

    # Rough token count using whitespace split
    df["token_count"] = df["text"].str.split().str.len()

    # Filter long articles
    long_articles = df[df["token_count"] > MAX_QA_TOKENS].copy()

    # Sort by length descending
    long_articles = long_articles.sort_values(
        "token_count",
        ascending=False
    )

    # Keep useful columns
    selected = (
    long_articles[
        [
            "article_id",
            "category_keyword",
            "token_count",
            "text",
        ]
    ]
    .head(30)
)

    # Export candidate set
    selected.to_csv(OUTPUT_PATH, index=False)

    print("\n=== ARTICLE SELECTION COMPLETE ===")
    print(f"Total articles: {len(df)}")
    print(f"Articles longer than {MAX_QA_TOKENS} tokens: {len(selected)}")

    print("\nTop 30 longest articles:")
    print(
        selected[
            ["article_id", "category_keyword", "token_count"]
        ]
        .head(30)
        .to_string(index=False)
    )

    print(f"\nSaved candidate articles to:\n{OUTPUT_PATH}")


if __name__ == "__main__":
    main()