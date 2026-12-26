"""Subdivide broad and unknown topics using the same window as pure_class."""
import re
def compile_rules(pairs):
    return [(d,b,re.compile(regex))for d,b,regex in pairs]
specific=compile_rules([
('Foundations','First-order logic and model theory',r'FirstOrder|ModelTheory|[Ff]ormula\.|Structure\.Interpretation|BoundedFormula|ElementaryEmbedding|Satisfiable'),
('Combinatorics','Matroids and independence',r'[Mm]atroid|IndepMatroid|IsBaseOf|Circuit\.IsCocircuit'),
('Computer science','Lean metaprogramming',r'\b(?:Lean\.(?:Meta|Core|Elab|Expr|Syntax)|MetaM|TermElabM|TacticM|Expr|Syntax|MVarId|FVarId|Environment|ParserDescr|MacroM|CommandElabM)\b'),
('Analysis','Fourier and harmonic analysis',r'[Ff]ourier|[Hh]armonicAnalysis|SchwartzMap|SchwartzSpace|LaplaceTransform'),
('Topology','Algebraic topology',r'AlgebraicTopology|SingularHomology|HomotopyGroup|FundamentalGroup|SimplicialObject|SSet\.'),
('Category theory','Limits and colimits',r'IsColimit|IsLimit\b|[Ll]imit[Cc]one|[Cc]olimit[Cc]ocone|HasColimit|HasLimit|[Pp]ullbackCone|[Pp]ushoutCocone'),
('Category theory','Functors and natural transformations',r' ⟶ | ⋙ | ≫ |Functor\.|Iso\.hom_inv_id|Yoneda|NatTrans|HasZeroObject'),
('Algebraic geometry','Schemes and locally ringed spaces',r'AlgebraicGeometry|Scheme\.|LocallyRinged|PresheafedSpace|ProjectiveSpectrum|Zariski'),
('Graph theory','Graphs and connectivity',r'SimpleGraph|IsSubgraph|[Mm]ultigraph|Graph\.Walk|IsHamiltonian|[Dd]igraph|Graph\.Coloring')
])
broad=compile_rules([
('Number theory','Modular arithmetic and congruences',r'\bZMOD\b|≡.*(?:MOD|ZMOD)|[Mm]od[Ee]q'),
('Number theory','Prime numbers and divisibility',r'∣|∤|Coprime|Nat\.Prime|\bPrime\b|[Ii]sPrime'),
('Number theory','Diophantine equations',r'Diophantine|[Pp]ell[Ee]q|[Ff]ermatLast'),
('Analysis','Trigonometric functions',r'Real\.(?:sin|cos|tan)|\b(?:sin|cos|tan|arccos|arcsin|arctan)\b|[Tt]rigonometric'),
('Analysis','Exponential and logarithmic functions',r'(?:Real|Complex)\.(?:log|exp|rpow)|\b(?:log|logb|exp)\b|[Ll]ogarithm|[Ee]xponential'),
('Analysis','Roots and radicals',r'(?:Real|NNReal|Complex)\.sqrt|[Ss]qrt|√'),
('Elementary mathematics','Complex arithmetic',r'ℂ|\bComplex\b'),
('Elementary mathematics','Inequalities over real numbers',r'(?s)(?:\bReal\b|ℝ).*(?:≤|≥| < | > )'),
('Elementary mathematics','Equations over real numbers',r'(?s)(?:\bReal\b|ℝ).* = '),
('Elementary mathematics','Integer inequalities',r'(?s)(?:\bInt\b|\bNat\b|ℕ|ℤ).*(?:≤|≥| < | > )'),
('Elementary mathematics','Integer equations',r'(?s)(?:\bInt\b|\bNat\b|ℕ|ℤ).* = ')
])
fallback=compile_rules([
('Abstract algebra','Polynomials and fields',r'\b(?:Field|DivisionRing|IsField|Polynomial|FiniteField|AlgebraicClosure|IsAlgClosed)\b'),
('Abstract algebra','Algebraic operations and identities',r'(?:^|_|\b)(?:mul|smul|pow|div|zpow|add|sub|neg|inv|nsmul|zsmul)(?:_|\b)|\b(?:Mul|Add|SMul|Sub|Div|Neg|GroupWithZero|IsScalarTower)\b| • '),
('Set theory','Sets and membership',r' ∈ | ∉ | ⊂ |[Ss]ingleton|[Pp]reimage|[Ss]imulUnion|[Pp]owerset'),
('Combinatorics','Counting and finite sums',r'∑|∏|\.card|[Ff]actorial|[Bb]inomial'),
('Order theory','Monotonicity and bounds',r'StrictMono|StrictAnti|[Mm]onotone|[Aa]ntitone|[Oo]rder[Bb]ot|[Oo]rder[Tt]op| ⊔ | ⊓ |[Ll]inearOrder|[Ss]emilattice'),
('Topology','Filters and neighborhoods',r'\batTop\b|\batBot\b|[Ff]ilter\.|[Nn]hds|[Ff]requently|[Ee]ventually|𝓝|∀ᶠ|∃ᶠ'),
('Foundations','Equivalences and functions',r'Equiv\.| ≃ |Equiv\.|\.symm\b|[Ll]eftInverse|[Rr]ightInverse|[Ff]unction\.|[Ii]nvolutive| ∘ '),
('Computer science','Products and sum types',r'Prod\.|[Pp]rod\.fst|[Pp]rod\.snd|Sum\.inl|Sum\.inr|Sigma\.mk|\.fst\b|\.snd\b'),
('Foundations','Logic and type theory',r' ↔ | ∧ | ∨ | ∃! |[Ii]sEmpty|[Dd]ecidable|[Ii]nhabited|[Nn]onempty|[Uu]nique |ProofIrrel|[Rr]eflexive|[Tt]ransitive|[Ss]ymmetric|[Aa]ntisymmetric'),
('Elementary mathematics','Arithmetic identities',r'(?:\d+|\w) (?:\+|\*|\^|/) (?:\d+|\w).* = |^(?:theorem|lemma)\s+\S+\s*:\s*\d+ [=≤<>≥] \d+')
])
def input_span(s,decl):
    m=decl.search(s)
    if m:
        j=s.find(':=',m.end(),m.end()+1300)
        visible=s[m.start():j if j>m.end()else m.end()+480]
    else:visible=s[:550]
    return visible[:650]
def refine(a,b,v):
    for d,c,r in specific:
        if r.search(v):return d,c
    if a in ('Elementary mathematics','Mathematics') or b in ('Elementary functions and inequalities','Modular arithmetic and congruences','Number fields and arithmetic'):
        if b=='Modular arithmetic and congruences'and('∣'not in v or re.search(r'ZMod|ZMOD|ModEq|≡| % ',v)):return a,b
        if b=='Number fields and arithmetic'and'Diophantine'not in v:return a,b
        for d,c,r in broad:
            if r.search(v):return d,c
        if a=='Mathematics':
            for d,c,r in fallback:
                if r.search(v):return d,c
    return a,b
