"""
Generates a spam-keyword word cloud image (base64 PNG) using the acid-green
/ dark SpamShield color palette, plus a plain ranked-list fallback for the
frontend's own SVG/HTML word cloud rendering.
"""
import base64
import io
import os
import pandas as pd

from services.highlighter import top_spam_keywords

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_PATH = os.path.join(BASE_DIR, "data", "raw", "emails.csv")


def _acid_green_color_func(word, font_size, position, orientation, random_state=None, **kwargs):
    import random as _r
    shades = ["#aaff00", "#8fe600", "#c6ff33", "#6fbf00", "#e0ff80"]
    return _r.choice(shades)


def get_keyword_ranking(top_n=50):
    if not os.path.exists(DATA_PATH):
        return []
    df = pd.read_csv(DATA_PATH).dropna()
    return top_spam_keywords(df["text"].tolist(), df["label"].tolist(), top_n=top_n)


def generate_wordcloud_png_base64(top_n=50):
    """Returns a base64-encoded PNG string, or None if wordcloud/data unavailable."""
    try:
        from wordcloud import WordCloud
    except ImportError:
        return None

    ranking = get_keyword_ranking(top_n=top_n)
    if not ranking:
        return None

    freqs = {item["word"]: item["weight"] for item in ranking}
    wc = WordCloud(
        width=900,
        height=500,
        background_color="#060a10",
        color_func=_acid_green_color_func,
        prefer_horizontal=0.9,
        margin=4,
    ).generate_from_frequencies(freqs)

    buf = io.BytesIO()
    wc.to_image().save(buf, format="PNG")
    return base64.b64encode(buf.getvalue()).decode("utf-8")
