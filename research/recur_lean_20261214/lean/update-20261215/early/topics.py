"""Path-first retrieval labels for historical Lean 0.1 and 0.2 files."""
import re
from pathlib import PurePosixPath

HOTT = [
    (r'trunc|hprop|hset|hlevel|squash','Truncation and homotopy levels'),
    (r'pushout|pullback|colim|limit|cone|join|susp|smash','Colimits and higher inductive constructions'),
    (r'sphere|circle|torus|hopf|loop|fundamental|homotopy_group|cover|π|/sn\.|/sinf','Spaces and homotopy groups'),
    (r'pointed|fiber|fibre|connected|fibration|pointing|/pmap','Pointed types and fibers'),
    (r'cohomol|homology|steenrod|spectrum|spectral|exact_couple|chain_complex','Homological constructions'),
    (r'groupoid|categor|functor|natural_transformation|precat|yoneda|adjunction','Categories and groupoids'),
    (r'equiv|univ|ua[./]|/path|/eq[./_]|concat|transport|hott/eq','Paths, equivalence and univalence'),
    (r'quot|/hit|/wtype|/w[./]|/basetypes','Quotients and inductive types'),
    (r'group|(?<!st)ring|module|algebra|monoid|field|matrix|abelian','Algebra in type theory'),
    (r'pi[./]|sigma|product|prod[./]|/sum[./]|nat[./]|/fin[./]|/types/|/type[./]','Type formers and basic types'),
    (r'tactic|rewrite|simp|intro|induct|automation','Proof methods'),
]
GENERAL = [
    ('Number theory','Primes and divisibility',r'prime|/gcd|divisib|/dvd|/lcm|factorial|/euclid'),
    ('Mathematics','Natural numbers and arithmetic',r'arith|/nat(?:[._/]|$)|/num(?:[./_]|$)|numeral|/binary|peano|add_|mul_|/pow[./]|/div[./]'),
    ('Mathematics','Integers and rational numbers',r'/int(?:eg|[./_])|/rat(?:ion|[./_])|/frac[./]'),
    ('Analysis','Limits and sequences',r'limit|/real(?:s|[./_])|cauchy|normed|/metric|/analysis|/filter[./]'),
    ('Abstract algebra','Algebraic structures',r'group|field|(?<!st)ring|monoid|lattice|/algebra|ideal[./]|homomorphism|semiring'),
    ('Mathematics','Sets, relations and order',r'/set[./_]|/setoid|/relation|partial_order|/order[./_]|/finset|/well_founded|/wf[./]|/equiv[./]'),
    ('Category theory','Categories and functors',r'category|categories|/functor|presheaf|/cat[./]'),
    ('Logic and foundations','Logic and equality',r'/logic|/heq|/eq(?:[./_]|ual)|/cast|/prop[./_]|/classical|/constructive|decidable|/quant|/forall|/exists|proposition|contradiction'),
    ('Logic and foundations','Dependent and inductive types',r'inductive|recursor|structure|/type[./]|/sigma|/src/.*(quotient|datatype)|/pi[./]|/subtype|/quotient|dependent'),
    ('Computer science','Data types and structures',r'/list|/vector|/array|/bool|/data/|/string|/char|/sum[./]|/prod[./]|/option|/tree|/fin[./]|/map[./]|/bitvec'),
    ('Logic and foundations','Kernel and library foundations',r'/core[./]|/kernel|/init[./]|/default[./]|/axiom|/builtin|prelude|foundation'),
    ('Theorem proving','Tactics and simplification',r'tactic|rewrite|simp|congr|induct|blast|/calc[./]|subst|assumption|/proof[./]|/refl[./]|/apply[./]'),
    ('Theorem proving','Parser and notation',r'notation|syntax|parser|lexer|token|binder|macro|prefix|infix|postfix|pretty|unicode|escape'),
    ('Theorem proving','Elaboration and type inference',r'universe|typeclass|class_|instance|elab|infer|coerc|cast|meta|unif|overload'),
    ('Theorem proving','Module system',r'namespace|/require|/import|export|/module[./]|/open[./]|section'),
    ('Theorem proving','Diagnostics and regression cases',r'error|fail|invalid|issue|exception|bug|crash|/bad'),
    ('Computer science','Programs and language features',r'compiler|runtime|/io[./]|/eval|/expr[./]|/system|/monad|/parser|/control'),
]
def label(path, project=''):
    low='/'+path.casefold().lstrip('/')
    if low.endswith('.hlean')or low.startswith('/hott/'):
        for pat,sub in HOTT:
            if re.search(pat,low):return 'Homotopy type theory',sub
        return 'Homotopy type theory','Other homotopy type theory'
    for domain,subject,pat in GENERAL:
        if re.search(pat,low):return domain,subject
    if low.startswith('/tests/'):return 'Theorem proving','Lean language regression cases'
    if low.startswith(('/doc/','/examples/')):return 'Theorem proving','Worked examples and tutorials'
    return 'Theorem proving','Library code and other examples'

def role(path):
    first=path.casefold().split('/')[0]
    return {'src':'implementation','hott':'HoTT library','library':'standard library',
            'tests':'compiler test','examples':'examples','doc':'documentation'}.get(first,'other')
