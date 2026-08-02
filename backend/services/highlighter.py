"""
Suspicious word / phrase highlighter.
Combines a curated spam-trigger lexicon with TF-IDF log-odds weights (when
the TF-IDF/NB model is loaded) to flag and explain suspicious tokens.
"""
import re

SUSPICIOUS_LEXICON = {
    "free": "Common bait word used to lower reader's guard",
    "winner": "Classic prize-scam trigger word",
    "congratulations": "Used to simulate good news / urgency",
    "urgent": "Creates false time pressure",
    "act now": "Pressure tactic to short-circuit careful reading",
    "click here": "Generic CTA typical of phishing links",
    "verify": "Common phishing request to harvest credentials",
    "password": "Credential-harvesting indicator",
    "bank details": "Financial data harvesting indicator",
    "wire transfer": "Common in advance-fee fraud",
    "credit card": "Financial data harvesting indicator",
    "guarantee": "Overpromising language often used in scams",
    "risk-free": "Overpromising language often used in scams",
    "limited time": "Artificial urgency / scarcity tactic",
    "cash prize": "Prize-scam indicator",
    "lottery": "Classic advance-fee lottery scam term",
    "viagra": "Common pharma-spam keyword",
    "weight loss": "Common health-spam keyword",
    "work from home": "Common in job/MLM scams",
    "crypto": "Common in investment-scam pitches",
    "investment opportunity": "Common in investment-scam pitches",
    "nigerian prince": "Iconic advance-fee fraud phrase",
    "unsubscribe": "Sometimes used to confirm live addresses to spammers",
    "100% free": "Overpromising language",
    "no cost": "Overpromising language",
    "double your": "Get-rich-quick indicator",
    "cheap": "Common in low-quality product spam",
    "buy now": "Aggressive sales CTA",
    "claim your": "Prize/refund-scam CTA",
    "suspended": "Fear-based account-scare tactic",
    "confirm your identity": "Phishing credential request",
}

URL_PATTERN = re.compile(r"https?://[^\s]+|www\.[^\s]+")
SHORTENER_DOMAINS = ("bit.ly", "tinyurl.com", "goo.gl", "t.co", "ow.ly", "is.gd")
IP_URL_PATTERN = re.compile(r"https?://\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}")
EXCESSIVE_CAPS = re.compile(r"\b[A-Z]{4,}\b")
EXCESSIVE_PUNCT = re.compile(r"[!?]{2,}")
MONEY_PATTERN = re.compile(r"\$\s?\d[\d,]*")


def find_suspicious_words(text: str):
    """Returns list of {word, reason, start, end} for UI highlighting."""
    if not text:
        return []
    findings = []
    lower_text = text.lower()

    for phrase, reason in SUSPICIOUS_LEXICON.items():
        for m in re.finditer(re.escape(phrase), lower_text):
            findings.append({
                "word": text[m.start():m.end()],
                "reason": reason,
                "start": m.start(),
                "end": m.end(),
                "category": "keyword",
            })

    for m in URL_PATTERN.finditer(text):
        url = m.group()
        reason = "Suspicious link"
        if any(d in url for d in SHORTENER_DOMAINS):
            reason = "Shortened URL — destination is hidden"
        if IP_URL_PATTERN.match(url):
            reason = "Raw IP address link — common phishing red flag"
        findings.append({"word": url, "reason": reason, "start": m.start(), "end": m.end(), "category": "url"})

    for m in EXCESSIVE_CAPS.finditer(text):
        findings.append({
            "word": m.group(), "reason": "Excessive capitalization (shouting)",
            "start": m.start(), "end": m.end(), "category": "style",
        })

    for m in EXCESSIVE_PUNCT.finditer(text):
        findings.append({
            "word": m.group(), "reason": "Excessive punctuation used for urgency",
            "start": m.start(), "end": m.end(), "category": "style",
        })

    for m in MONEY_PATTERN.finditer(text):
        findings.append({
            "word": m.group(), "reason": "Monetary amount mentioned — common in scams",
            "start": m.start(), "end": m.end(), "category": "money",
        })

    # de-duplicate overlapping matches, keep longest per span start
    findings.sort(key=lambda x: (x["start"], -(x["end"] - x["start"])))
    deduped = []
    last_end = -1
    for f in findings:
        if f["start"] >= last_end:
            deduped.append(f)
            last_end = f["end"]
    return deduped


def top_spam_keywords(texts, labels, top_n=50):
    """Extract top N spam-associated keywords for the word cloud, using
    simple frequency-in-spam-vs-ham differential scoring."""
    from collections import Counter
    import string

    spam_counter = Counter()
    ham_counter = Counter()
    stop = {"the", "a", "an", "and", "to", "of", "in", "is", "for", "on", "your", "you",
            "this", "with", "at", "it", "be", "are", "or", "as", "from", "that"}

    for text, label in zip(texts, labels):
        words = [w.strip(string.punctuation).lower() for w in text.split()]
        words = [w for w in words if w and w not in stop and len(w) > 2]
        if str(label).lower() == "spam":
            spam_counter.update(words)
        else:
            ham_counter.update(words)

    scores = {}
    for word, count in spam_counter.items():
        ham_count = ham_counter.get(word, 0)
        scores[word] = count - 0.5 * ham_count

    ranked = sorted(scores.items(), key=lambda x: x[1], reverse=True)[:top_n]
    return [{"word": w, "weight": max(1, int(s))} for w, s in ranked if s > 0]
