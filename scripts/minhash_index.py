"""Deterministic MinHash/LSH candidate retrieval with verified shingle overlap.

The index is on disk. Approximate retrieval can miss duplicates; Jaccard is
computed over the original 64-bit hashed shingle sets, not over signatures.
"""
import hashlib
import sqlite3
import struct

PRIME = (1 << 89) - 1  # Mersenne prime, larger than a 64-bit shingle hash.
PERMUTATIONS = 64
BANDS = 16
ROWS = PERMUTATIONS // BANDS

def _coeff(i, salt):
    return int.from_bytes(hashlib.sha256(f"minhash-v1:{salt}:{i}".encode()).digest(),"big") % (PRIME-1) + 1

COEFFS = tuple((_coeff(i,"a"),_coeff(i,"b")) for i in range(PERMUTATIONS))

class CandidateOverflow(ValueError):
    """The candidate search exceeded the explicit limit; do not accept the row."""

def signature(features):
    if not features:
        return None
    if any(not isinstance(h,bytes) or len(h)!=8 for h in features):
        raise ValueError("Expected 64-bit hashed shingles")
    xs = tuple(int.from_bytes(h,"big") for h in features)
    return tuple(min((a*x+b)%PRIME for x in xs) for a,b in COEFFS)

def band_keys(sig):
    if sig is None:
        return ()
    if len(sig)!=PERMUTATIONS:
        raise ValueError("Unexpected signature size")
    return tuple(hashlib.sha256(bytes([i])+b"".join(x.to_bytes(12,"big") for x in sig[i*ROWS:(i+1)*ROWS])).digest() for i in range(BANDS))

def pack(features):
    return b"".join(sorted(features))

def unpack(blob):
    if len(blob)%8:
        raise ValueError("Invalid shingle record")
    return {blob[i:i+8] for i in range(0,len(blob),8)}

def jaccard(a,b):
    union=len(a|b)
    return len(a&b)/union if union else 0.0

class Index:
    def __init__(self,path):
        self.db=sqlite3.connect(path)
        self.db.execute("PRAGMA foreign_keys=ON")
        self.db.execute("PRAGMA cache_size=-32768")
        self.db.executescript("""
            CREATE TABLE docs(id TEXT PRIMARY KEY, split TEXT NOT NULL, features BLOB NOT NULL);
            CREATE TABLE buckets(band BLOB NOT NULL, id TEXT NOT NULL REFERENCES docs(id), PRIMARY KEY(band,id));
            CREATE TABLE records(id TEXT PRIMARY KEY);
            CREATE TABLE groups(id TEXT PRIMARY KEY, split TEXT NOT NULL);
        """)

    def register(self,ident,group,split):
        if self.db.execute("SELECT 1 FROM records WHERE id=?",(ident,)).fetchone():
            raise ValueError("Duplicate input document ID: "+ident)
        prev=self.db.execute("SELECT split FROM groups WHERE id=?",(group,)).fetchone()
        if prev and prev[0]!=split:
            raise ValueError("Input group crosses train/validation: "+group)
        self.db.execute("INSERT INTO records VALUES (?)",(ident,))
        if not prev:
            self.db.execute("INSERT INTO groups VALUES (?,?)",(group,split))

    def add(self,ident,split,features,sig):
        self.db.execute("INSERT INTO docs VALUES (?,?,?)",(ident,split,pack(features)))
        self.db.executemany("INSERT INTO buckets VALUES (?,?)",[(key,ident) for key in band_keys(sig)])

    def match(self,features,sig,threshold,max_candidates):
        if not 0<threshold<=1 or max_candidates<1:
            raise ValueError("Invalid candidate search bounds")
        keys=band_keys(sig)
        if not keys:
            return None,0
        placeholders=",".join("?" for _ in keys)
        rows=self.db.execute(f"SELECT DISTINCT id FROM buckets WHERE band IN ({placeholders}) ORDER BY id LIMIT ?",(*keys,max_candidates+1)).fetchall()
        if len(rows)>max_candidates:
            raise CandidateOverflow("MinHash candidate cap exceeded")
        best=None
        for (ident,) in rows:
            split,blob=self.db.execute("SELECT split,features FROM docs WHERE id=?",(ident,)).fetchone()
            similarity=jaccard(features,unpack(blob))
            if similarity>=threshold:
                # Validation matches take priority; then highest similarity and stable ID.
                rank=(split!="validation",-similarity,ident)
                if best is None or rank<best[0]:
                    best=(rank,{"matched_id":ident,"matched_split":split,"jaccard":similarity})
        return (best[1] if best else None),len(rows)

    def close(self):
        self.db.commit()
        self.db.close()
