"""Hash generated Lean sources and diagnostics after dropping only the parent path."""
import hashlib
import json
from pathlib import Path
import sys


def audit(path):
    data = {}
    for folder in sorted(path.iterdir()):
        if not (folder / "checks.json").is_file():
            continue
        checks = json.loads((folder / "checks.json").read_bytes())
        d = {}
        for n, expected in checks["hashes"].items():
            p = folder / n
            buf = p.read_bytes()
            if hashlib.sha256(buf).hexdigest() != expected:
                raise ValueError(n)
            if n.endswith(".log"):
                messages = []
                for line in buf.splitlines():
                    v = json.loads(line)
                    v["fileName"] = Path(v["fileName"]).name
                    messages.append(json.dumps(v, sort_keys=True, ensure_ascii=False, separators=(",", ":")))
                buf = ("\n".join(messages)+"\n").encode()
            d[n] = hashlib.sha256(buf).hexdigest()
        data[folder.name] = d
    if len(data) != 8:
        raise ValueError("Eight complete replay folders required")
    return data


if __name__ == "__main__":
    print(json.dumps(audit(Path(sys.argv[1])), indent=2, sort_keys=True))
