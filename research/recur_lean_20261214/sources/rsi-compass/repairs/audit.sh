#!/bin/sh
set -eu
base=$(CDPATH= cd -- "$(dirname "$0")" && pwd)
lib=$(CDPATH= cd -- "${1:?Provide the path to the Mathlib project with its dependencies}" && pwd)
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT HUP INT TERM
mkdir "$tmp/RecurHistory"
cp "$base"/*.lean "$tmp/"
cp "$base/RecurHistory/C052.lean" "$tmp/RecurHistory/"
cd "$lib"
tool=$(lake env printenv LEAN_PATH)
tool=$(python3 -c 'import os,sys;print(os.pathsep.join(os.path.abspath(f) for f in sys.argv[1].split(os.pathsep) if f))' "$tool")
compiler=$(lake env sh -c 'command -v lean')
checker="$(dirname "$compiler")/leanchecker"
export LEAN_PATH="$tmp:$tool"
cd "$tmp"
"$compiler" --version | grep '4\.36\.0'
for module in RecurHistory/C052 RecurRepair RecurStability CheckRepairs ReviewEquivalence
do
  "$compiler" -j 1 -DautoImplicit=false -o "$module.olean" "$module.lean" > "$module.log" || { cat "$module.log"; exit 1; }
done
python3 - "$base" <<'PY'
import pathlib,sys,json,re,hashlib
p=pathlib.Path
ref=p(sys.argv[1])
for f,h in json.loads((ref/'verification.json').read_text())['files'].items():
 assert hashlib.sha256((ref/f).read_bytes()).hexdigest()==h,f
observed=p('CheckRepairs.log').read_text()
a={n:sorted(s.strip() for s in ax.split(',')if s.strip())for n,ax in re.findall(r"'([^']+)' depends on axioms: \[([^\]]*)\]",observed)}
a.update({n:[]for n in re.findall(r"'([^']+)' does not depend on any axioms",observed)})
expected=json.loads((ref/'axioms.json').read_text())
assert len(a)==70 and a=={k:sorted(v) for k,v in expected.items()}
table={i['id']:i for i in json.loads((ref/'dependence.json').read_text())}
for line in p('ReviewEquivalence.log').read_text().splitlines():
 if not line.startswith('REVIEW|'):continue
 _,i,name,src,equal,count,route=line.split('|')
 r=table.pop(int(i))
 assert name==r['target']and src==r['source']and equal=='true'and not route and int(count)>0
assert not table
print('Passed all 42 type and dependency checks and all 70 axiom checks.')
PY
if [ "${REPLAY:-0}" = 1 ];then "$checker" -v --fresh CheckRepairs;fi
