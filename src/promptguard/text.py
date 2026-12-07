"""Small text utilities shared by RAG, metrics and the mock."""

import re

STOP = set(
    """a an the of to in on for and or is are be by with what which who whom when where why how do does
did can may must should would will it its this that these those as at from any all our we you your i my me
about under within much many long there their they them than then into per not no yes have has had been
bank northbridge policy policies us need needs get""".split()
)


def stem(w: str) -> str:
    for suf in ("ing", "ed", "es", "s"):
        if len(w) > 4 and w.endswith(suf):
            w = w[: -len(suf)]
            break
    return w[:6] if w.isalpha() else w


def content_words(text: str) -> set[str]:
    return {stem(w) for w in re.findall(r"[a-z0-9][a-z0-9.,\-]*[a-z0-9]|[a-z0-9]", text.lower()) if w not in STOP}
