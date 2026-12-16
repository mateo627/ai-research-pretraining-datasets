# Canonical signatures used only for a conservative second exclusion pass.
import hashlib,re
DECL=re.compile(r'(?m)^[ \t]*(?:@\[[^\]\n]*\][ \t]+)?(?:theorem|lemma)[ \t]+([^\s(:{\[]+)')
PRE=re.compile(r'(?m)^(?:[ \t]*(?:import|open|set_option)[ \t]+[^\n]*\n|[ \t]*\n)*\Z')
def single(s):
    if ('theorem ' not in s and 'lemma 'not in s and 'theorem\t'not in s and 'lemma\t'not in s)or ':='not in s:return None
    m=DECL.search(s)
    if not m or m.start()>4000 or ('"' in s) or ('/-' in s)or ('--' in s)or '«'in s or '»'in s:return None
    if m.start()and not PRE.fullmatch(s[:m.start()]):return None
    if DECL.search(s,m.end()):return None
    # Keep theorem/lemma kind, attributes and full goal plus proof.
    # Only the declared name and the same limited preambles as pass 1 are ignored.
    rest=s[m.end():]
    if ':='not in rest or not rest.rsplit(':=',1)[1].strip():return None
    return ' '.join((s[m.start():m.start(1)]+'_ '+rest).split())
def key(s):
    u=single(s)
    return hashlib.sha256(u.encode()).digest() if u is not None else None
