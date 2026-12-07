#!/usr/bin/env python3
"""Prepare explicit Lean axiom audits and parse their transcripts conservatively.
This script does not execute Lean, trust upstream code or certify theorem semantics.
"""
import argparse
import json
from pathlib import Path
import re
from batch_acquire import load, save, digest
ALLOWED={"propext","Classical.choice","Quot.sound"}
IDENT=re.compile(r"[A-Za-z_][A-Za-z_0-9']*(?:\.[A-Za-z_][A-Za-z_0-9']*)*")
# Deliberately accept only complete single-line reports. Wrapped, qualified,
# or unrecognized output requires manual review rather than guessed clearance.
START=re.compile(r"^'([^'\r\n]+)' (?:depends on axioms: \[([^\[\]\r\n]*)\]|does not depend on any axioms)[ \t]*$",re.MULTILINE)
def generate(spec,output):
    imports=spec["imports"]
    declarations=spec["declarations"]
    if not imports or not declarations or len(set(declarations))!=len(declarations) or not all(isinstance(x,str) and IDENT.fullmatch(x) for x in imports+declarations):
        raise ValueError("Specify unique ordinary Lean identifiers and imports; quoted/unicode identifiers require manual audit")
    with Path(output).open("x",encoding="utf-8",newline="\n") as f:
        f.write("\n".join("import "+x for x in imports)+"\n\n")
        f.write("\n".join("#print axioms "+x for x in declarations)+"\n")
def analyze(spec,transcript,exit_code):
    declarations=spec["declarations"]
    if not declarations or len(set(declarations))!=len(declarations):
        raise ValueError("Axiom audit requires unique nonempty declarations")
    found={}
    transcript=transcript.replace("\r\n","\n")
    # Any malformed report-like line invalidates the transcript, even if a
    # later line for the same declaration looks valid.
    malformed=any(("depends on axioms:" in line or "does not depend on any axioms" in line)
                  and not START.fullmatch(line) for line in transcript.splitlines())
    for m in START.finditer(transcript):
        name=m.group(1)
        if name in found:
            raise ValueError("Duplicate axiom report: "+name)
        found[name]=sorted(set(x.strip() for x in (m.group(2) or "").split(",") if x.strip()))
    unexpected=set(found)-set(spec["declarations"])
    errors=bool(re.search(r"(?im)(?:^|\s)error:",transcript))
    result=[]
    for name in spec["declarations"]:
        axioms=found.get(name)
        rejected=[] if axioms is None else sorted(set(axioms)-ALLOWED)
        ok=exit_code==0 and not errors and not malformed and not unexpected and axioms is not None and not rejected
        result.append({"declaration":name,"axioms":axioms,"unapproved_axioms":rejected,"status":"axiom_screen_pass" if ok else "review_required"})
    return result
def main():
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest="cmd",required=True)
    g=sub.add_parser("generate")
    g.add_argument("spec",type=Path)
    g.add_argument("--out",type=Path,required=True)
    a=sub.add_parser("analyze")
    a.add_argument("spec",type=Path)
    a.add_argument("transcript",type=Path)
    a.add_argument("--lean-exit-code",type=int,required=True)
    a.add_argument("--out",type=Path,required=True)
    x=p.parse_args()
    spec=load(x.spec)
    if x.cmd=="generate":
        generate(spec,x.out)
    else:
        rows=analyze(spec,x.transcript.read_text(encoding="utf-8"),x.lean_exit_code)
        report={"schema":1,"status":"operator_supplied_transcript_screen_only","spec_sha256":digest(x.spec),"transcript_sha256":digest(x.transcript),"lean_exit_code":x.lean_exit_code,"declarations":rows,"warnings":["Not proof of transcript authenticity, toolchain, semantic equivalence, complete coverage or absence of leakage. Independent sandboxed execution and human review required."]}
        save(x.out,report)
        if any(r["status"]!="axiom_screen_pass" for r in rows):
            raise SystemExit(2)
if __name__=="__main__":
    main()
