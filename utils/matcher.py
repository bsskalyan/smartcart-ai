import re
from difflib import SequenceMatcher


def _normalize(text):
    return re.sub(r"[^a-z0-9\s]", " ", text.lower()).split()


def match_product(user_input, product_name, threshold=0.6):
    user_tokens = _normalize(user_input)
    product_tokens = _normalize(product_name)

    if not user_tokens or not product_tokens:
        return False

    user_text = " ".join(user_tokens)
    product_text = " ".join(product_tokens)

    if user_text in product_text:
        return True

    overlap_ratio = len(set(user_tokens) & set(product_tokens)) / len(set(user_tokens))
    similarity_ratio = SequenceMatcher(None, user_text, product_text).ratio()

    return overlap_ratio > 0 or similarity_ratio >= threshold
