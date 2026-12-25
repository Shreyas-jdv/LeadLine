"""Extractive title generation from a paragraph.

The engine reads a paragraph and composes titles from the paragraph's own
words. It downloads nothing, calls no API and needs no model: it scores
sentences, extracts keyphrases and capitalised names, then assembles a
small set of title styles from that evidence.

Standard library only.
"""

import re
from collections import Counter

STOPWORDS = frozenset(
    """
    a about above after again against all am an and any are as at be because
    been before being below between both but by could did do does doing down
    during each few for from further had has have having he her here hers
    herself him himself his how i if in into is it its itself let me more most
    my nor of on once only or other our ours ourselves out over own same she
    should so some such than that the their theirs them themselves then there
    these they this those through to too under until up very was we were what
    when where which while who whom why with would you your yours yourself
    yourselves also one two first get make made many much well back still even
    new now way may might must shall will can just like per via among within
    without across around however although though since despite towards toward
    upon along behind beyond plus except
    """.split()
)

WORD_RE = re.compile(r"[A-Za-z][A-Za-z'-]*")
SENTENCE_RE = re.compile(r"[^.!?]+[.!?]+|[^.!?]+$")
CAPITALISED_RE = re.compile(
    r"\b[A-Z][A-Za-z'-]+"
    r"(?:\s+(?:of|the|and|for|de)\s+[A-Z][A-Za-z'-]+|\s+[A-Z][A-Za-z'-]+)*"
)

# Words that may sit inside a capitalised name without ending it.
CONNECTORS = {"of", "the", "and", "for", "de"}

ALL_STYLES = ("concise", "descriptive", "lead", "question")


def _tokens(text):
    return WORD_RE.findall(text.lower())


def _content_words(text):
    return [t for t in _tokens(text) if len(t) >= 3 and t not in STOPWORDS]


def split_sentences(text):
    parts = [p.strip() for p in SENTENCE_RE.findall(text)]
    return [p for p in parts if _tokens(p)]


def _word_scores(words):
    counts = Counter(words)
    if not counts:
        return {}
    top = max(counts.values())
    return {w: c / top for w, c in counts.items()}


def score_sentences(sentences, word_scores):
    """Score each sentence: content-word evidence plus an early-position bonus."""
    scored = []
    for i, sentence in enumerate(sentences):
        words = [w for w in _content_words(sentence)]
        if not words:
            continue
        base = sum(word_scores.get(w, 0.0) for w in words) / (len(words) ** 0.5)
        position_bonus = 1.0 + (0.9 / (i + 1))
        scored.append((sentence, base * position_bonus))
    scored.sort(key=lambda pair: pair[1], reverse=True)
    return scored


def _ngrams(words, n):
    return [" ".join(words[i : i + n]) for i in range(len(words) - n + 1)]


def extract_keyphrases(text, word_scores, limit=10):
    """Keyphrases from the raw token stream of each sentence.

    Phrases keep their natural wording (small joining words stay inside a
    phrase) but must start and end on a content word, so a phrase like
    "solar panel keeps working" can win while "in your head for" cannot.
    """
    candidates = {}
    for sentence in split_sentences(text):
        words = _tokens(sentence)
        for n in (1, 2, 3, 4):
            for phrase in _ngrams(words, n):
                parts = phrase.split()
                if parts[0] in STOPWORDS or parts[-1] in STOPWORDS:
                    continue
                if len(parts[0]) < 3 or len(parts[-1]) < 3:
                    continue
                if not any(p not in STOPWORDS for p in parts):
                    continue
                candidates[phrase] = candidates.get(phrase, 0) + 1
    scored = []
    for phrase, freq in candidates.items():
        parts = phrase.split()
        content = [p for p in parts if p not in STOPWORDS]
        score = sum(word_scores.get(w, 0.0) for w in content)
        score *= 1.0 + 0.2 * (len(content) - 1)  # favour fuller phrases
        score *= 1.0 + 0.15 * (freq - 1)  # favour repeated phrases
        scored.append((phrase, score))
    scored.sort(key=lambda pair: pair[1], reverse=True)
    # Drop phrases that are fully contained in a stronger phrase.
    kept = []
    for phrase, score in scored:
        if any(phrase != other and phrase in other for other, _ in kept):
            continue
        kept.append((phrase, score))
        if len(kept) >= limit:
            break
    return kept


def extract_names(text):
    """Capitalised sequences (names, places, organisations) in original casing."""
    names = []
    for match in CAPITALISED_RE.findall(text):
        cleaned = match.strip()
        words = cleaned.split()
        while len(words) > 1 and words[0].lower() in STOPWORDS:
            words.pop(0)
        cleaned = " ".join(words)
        if len(words) < 1 or words[-1].lower() in CONNECTORS:
            continue
        # A single capitalised word at a sentence start is not evidence of a
        # name; require either two words or a repeat later in the text.
        if len(words) == 1:
            if text.count(cleaned) < 2:
                continue
        if cleaned.lower() in STOPWORDS:
            continue
        if cleaned not in names:
            names.append(cleaned)
    return names


def _title_case(phrase):
    out = []
    for i, word in enumerate(phrase.split()):
        if i > 0 and word in CONNECTORS:
            out.append(word)
        else:
            out.append(word.capitalize())
    return " ".join(out)


def _sentence_case(text):
    text = text.strip()
    return text[:1].upper() + text[1:] if text else text


def _trim_lead(sentence, max_words=11):
    clause = re.split(r"[,;:]", sentence)[0].strip()
    words = clause.rstrip(".!?").split()
    if len(words) > max_words:
        words = words[:max_words]
        while words and words[-1].lower() in STOPWORDS:
            words.pop()
    return _sentence_case(" ".join(words))


def _find_question(sentences):
    for sentence in sentences:
        if sentence.rstrip().endswith("?"):
            cleaned = " ".join(sentence.split())
            return _sentence_case(cleaned)
    return None


def generate_titles(paragraph, styles=None):
    """Return a list of {"style": ..., "title": ...} dicts for a paragraph.

    Styles: concise, descriptive, lead, question. The question style is
    included only when the paragraph itself contains a question.
    Raises ValueError for empty or wordless input.
    """
    if paragraph is None or not _tokens(paragraph):
        raise ValueError("A paragraph with at least one word is required.")
    wanted = [s for s in (styles or ALL_STYLES) if s in ALL_STYLES]

    sentences = split_sentences(paragraph)
    word_scores = _word_scores(_content_words(paragraph))
    ranked_sentences = score_sentences(sentences, word_scores)
    keyphrases = extract_keyphrases(paragraph, word_scores, limit=25)
    names = extract_names(paragraph)

    if not keyphrases:
        raise ValueError("The paragraph has no usable content words.")

    top_phrase = keyphrases[0][0]
    # Prefer a name for the headline slot when the text leans on one.
    headline_phrase = top_phrase
    for name in names:
        lowered = name.lower()
        if any(word in word_scores for word in lowered.split()):
            headline_phrase = lowered
            break

    titles = []

    if "concise" in wanted:
        titles.append({"style": "concise", "title": _title_case(headline_phrase)})

    if "descriptive" in wanted:
        headline_words = {w for w in headline_phrase.split() if w not in STOPWORDS}
        second = None
        for phrase, _ in keyphrases:
            phrase_words = {w for w in phrase.split() if w not in STOPWORDS}
            if phrase != headline_phrase and not (phrase_words & headline_words):
                second = phrase
                break
        if second:
            title = _title_case(headline_phrase) + ": " + _title_case(second)
        else:
            title = _title_case(headline_phrase)
        titles.append({"style": "descriptive", "title": title})

    if "lead" in wanted and ranked_sentences:
        titles.append({"style": "lead", "title": _trim_lead(ranked_sentences[0][0])})

    if "question" in wanted:
        question = _find_question(sentences)
        if question:
            titles.append({"style": "question", "title": question})

    return titles
