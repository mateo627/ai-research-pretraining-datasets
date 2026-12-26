"""A conservative isolated proof key shared by the archived source comparisons."""
import hashlib,re
import pure_key
# The core parser handles preambles, marker exclusions and single declarations.
# The extra pass removes simple non-nested comments and unifies lemma/theorem.
BLOCK=re.compile(r'/-((?:(?!/-|-/).)*)-/',re.S)
def normalized(s):
    if ':='not in s or ('theorem'not in s and 'lemma'not in s):return
    if '"' in s or '«'in s or '»'in s:return
    if '/-'in s:
        s=BLOCK.sub(' ',s)
        if '/-'in s or '-/'in s:return
    if '--'in s:s=re.sub(r'--[^\n]*',' ',s)
    u=pure_key.single(s)
    if not u:return
    if ':='in u:u=re.sub(r'\s*:=\s*',' := ',u)
    return re.sub(r'^((?:@\[[^\]]+\]\s*)?)lemma ',r'\1theorem ',u,1)if 'lemma 'in u else u
def digest(s):
    a=normalized(s)
    return hashlib.sha256(a.encode('utf-8')).digest()if a is not None else None
