"""Explainable, deterministic document features, not a learned quality classifier."""
from collections import Counter
import math
import re

VERSION="heuristics-v1"
WORD=re.compile(r"\w+",re.UNICODE)
MATH=re.compile(r"\\(?:frac|sum|int|sqrt|begin|lim|forall|exists|cdot|alpha|beta|lambda)\b|[∑∫√∀∃∈≤≥≠∞∂]|\b(?:theorem|lemma|proof|equation|matrix|integral|derivative|polynomial|conjecture|eigenvalue|bijection|prime number)\b",re.I)
CODE=re.compile(r"(?m)^\s*(?:def |class |import |from \w+ import |function |fn |const |let |#include|public (?:class|static)|SELECT )|[\x60]{3}|\b(?:algorithm|runtime complexity|unit test|compiler|recursion|pseudocode)\b",re.I)
SCIENCE=re.compile(r"\b(?:experiment|hypothesis|measurement|observed|sample size|confidence interval|methodology|simulation|molecule|protein|quantum|temperature|laboratory|statistical significance)\b",re.I)
FORMAL=re.compile(r"(?m)^\s*(?:theorem|lemma|def|axiom|instance|namespace|import Mathlib)\s+[\w.]+|:=\s*by\b|#print axioms")
EXPLAIN=re.compile(r"\b(?:because|therefore|since|hence|for example|we obtain|it follows|in contrast|suppose|consider|first|finally)\b",re.I)

def bucket(value):
    return "0-19" if value<20 else "20-39" if value<40 else "40-59" if value<60 else "60-79" if value<80 else "80-100"

def features(text,tokens):
    if not isinstance(text,str) or not text.strip() or type(tokens) is not int or tokens<1:
        raise ValueError("Invalid document or tokenizer count")
    words=WORD.findall(text.casefold())
    count=len(words)
    unique=len(set(words))
    lines=[line.strip() for line in text.splitlines() if line.strip()]
    repeated=1-len(set(lines))/len(lines) if lines else 0.0
    nonspace=sum(not c.isspace() for c in text)
    math_hits=len(MATH.findall(text))
    code_hits=len(CODE.findall(text))
    science_hits=len(SCIENCE.findall(text))
    formal_hits=len(FORMAL.findall(text))
    explain_hits=len(EXPLAIN.findall(text))
    # Normalize repetition using bounded local windows rather than favoring
    # short documents simply because their global vocabulary is small.
    windows=[words[i:i+128] for i in range(0,count,128)]
    diversity=sum(len(set(w))/len(w) for w in windows)/len(windows) if windows else 0.0
    scale=max(count,40)
    relevance={k:round(min(100,1000*n/scale),2) for k,n in (("math",math_hits),("code",code_hits),("science",science_hits),("formal",formal_hits))}
    if formal_hits>=2:
        domain="formal_candidate"
    elif max(math_hits,code_hits,science_hits)==0:
        domain="general_or_unknown"
    else:
        domain=max(("math","code","science"),key=lambda k:(relevance[k],k))
    # Explicit heuristics, not a calibrated probability or a correctness score.
    structure=min(1,explain_hits/3)
    lexical=min(1,diversity/0.75)
    length_support=min(1,nonspace/300)
    repetition_support=1-repeated
    score=round(100*(0.35*lexical+0.30*repetition_support+0.20*length_support+0.15*structure))
    return {"version":VERSION,"heuristic_score":score,"domain_hint":domain,
            "math_relevance":relevance["math"],"code_relevance":relevance["code"],
            "science_relevance":relevance["science"],"formal_relevance":relevance["formal"],
            "word_count":count,"unique_words":unique,"window_lexical_diversity":round(diversity,6),
            "repeat_line_fraction":round(repeated,6),"chars_per_token":round(len(text)/tokens,6),
            "unique_words_per_token":round(unique/tokens,6),"explanatory_markers":explain_hits}
