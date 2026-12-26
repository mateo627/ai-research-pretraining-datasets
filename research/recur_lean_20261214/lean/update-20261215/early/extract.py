"""Conservative syntactic filters shared with the earlier name task."""
import bisect,re,collections as c
def spaces(text):
    buf=list(text);level=0;string=False;esc=False;i=0
    while i<len(buf):
        u=text[i:i+2];k=text[i]
        if string:
            if k!='\n':buf[i]=' '
            if esc:esc=False
            elif k=='\\':esc=True
            elif k=='"':string=False
        elif u=='/-':
            level+=1;buf[i]=buf[i+1]=' ';i+=1
        elif level:
            if u=='-/':level-=1;buf[i]=buf[i+1]=' ';i+=1
            elif k!='\n':buf[i]=' '
        elif u=='--':
            j=text.find('\n',i);j=j if j>=0 else len(buf)
            buf[i:j]=' '*(j-i);i=j-1
        elif k=='"':string=True;buf[i]=' '
        i+=1
    return ''.join(buf)
intro=re.compile(r"""(?m)^[ \t]*(?:@\[[^\]\n]{1,220}\][ \t]+)*(?:(?:private|protected|nonrec|public|unsafe|noncomputable)[ \t]+)*(theorem|lemma)[ \t]+(?:\[[^\]\n]{1,120}\][ \t]+)*([^\s:=\[\]{}()«»"@,;|]+)(?=[\s:\[({])""")
newcmd=re.compile(r"(?m)^(?:namespace|section|theorem|lemma|instance|example|def|definition|axiom|variable|import|end|check|open|notation|local)\b|^@\[")
def statement_end(s):
    stack=[];mates={')':'(',']':'[','}':'{','⟩':'⟨','⦄':'⦃'}
    has_colon=False
    for i,k in enumerate(s):
        if not stack and s[i:i+2]==':=':return i if has_colon else None
        if k in '([{⟨⦃':stack.append(k)
        elif k in mates:
            if not stack or mates[k]!=stack.pop():return None
        elif not stack and k==':':has_colon=True
        elif not stack and k=='|':return None
    return None
def spans(text,errors=None):
    if errors is None:errors=c.Counter()
    filtered=spaces(text);starts=list(intro.finditer(filtered));breaks=[i for i,x in enumerate(text)if x=='\n']
    for pos,m in enumerate(starts):
        k=m[1];name=m[2];i=m.end(2)
        if name in ('_','by','where','let','private','protected','end')or name.endswith('.')or len(name)>220:
            errors['unsupported name']+=1;continue
        block=filtered[i:min((starts[pos+1].start()if pos+1<len(starts)else len(text)),i+5000)]
        off=statement_end(block)
        if off is None or off<=0:
            errors['no balanced signature']+=1;continue
        raw=text[i:i+off];b=block[:off]
        if newcmd.search(b)or any(t in raw for t in ('"',chr(96),'/-','--','#','__NAME__','\x00'))or re.search(r'\b(?:sorry|admit)\b',b):
            errors['unsupported text or comment']+=1;continue
        sig=' '.join(b.split())
        if not sig or sig.endswith(':') or sig.startswith(('.',':='))or '\ufffd'in sig or len(sig)>3000:
            errors['unsupported signature']+=1;continue
        if re.search(r'(?<![\w\'.])'+re.escape(name)+r'(?![\w\'])',sig):
            errors['label in statement']+=1;continue
        if text[m.start(2):m.end(2)]!=name or text[i+off:i+off+2]!=':=':raise AssertionError('coordinates')
        yield dict(kind=k,name=name,signature=sig,first=1+bisect.bisect_left(breaks,m.start()),last=1+bisect.bisect_left(breaks,i+off),start=m.start(1),name_start=m.start(2),name_end=i,end=i+off)
