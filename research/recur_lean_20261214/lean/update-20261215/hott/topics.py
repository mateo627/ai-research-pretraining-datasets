"""Ordered subject labels for Lean 2 homotopy type theory source files."""
import re

def topic(path,main):
    p=path.lower().removesuffix('.hlean')
    leaf=p.split('/')[-1]
    if re.search('serre|exact_couple|spectral_seq',p):return 'Algebraic topology','Serre spectral sequence and exact couples'
    if re.search('eilenberg|maclane|/em$|/em_|^em_|/em[0-9]',p):return 'Algebraic topology','Eilenberg–Mac Lane spaces'
    if re.search('/les|/splice$|/sec86$',p):return 'Algebraic topology','Long exact sequences and homotopy groups'
    if re.search('cohomol|/chain_complex|/homology|cup_product|cap_product',p):return 'Algebraic topology','Homology and cohomology'
    if re.search('spectrum|spectrification|/spectra',p):return 'Algebraic topology','Spectra and spectrification'
    if re.search('/degree$|projective|rp2|moebius|torus|sinf|sphere|fibration|cover|fundamental_group|/hopf',p):return 'Algebraic topology','Spaces and fibrations'
    if re.search('equivalence|univalent|precategory|category|functor|yoneda|natural_transformation|precat',p)and 'weak_univalence' not in p:return 'Category theory','Categories, functors and equivalences'
    if re.search('^cpp$|trunc|hlevel|hprop|hset',leaf):return 'Homotopy type theory','Truncation and homotopy levels'
    if re.search('groupoid|quotient|quotients|/quot|refl_quotient|crazy_hits|^disc$|/disc$',p):return 'Homotopy type theory','Quotients and higher inductive types'
    if re.search('colim|pushout|pullback|three_by_three|3x3|/limit|/cone|^colimit/',p):return 'Homotopy type theory','Limits and colimits'
    if re.search('pointed|susp|smash|wedge|join|loop|/circle|/cofiber',p):return 'Homotopy type theory','Pointed types, suspensions and smash products'
    if re.search('higher_group|inf_group|/omega_group|/infinite_group',p):return 'Homotopy type theory','Higher groups'
    if re.search('group|ring|module|algebra|monoid|field|matrix|abelian|ideal|graded|exactness',p):return 'Abstract algebra','Groups, modules and exactness'
    if re.search('path|concat|univalence|equiv|id_embedding|/eq|cube|pyoneda',p):return 'Homotopy type theory','Paths, equivalences and univalence'
    if re.search('choice|/fin$|logic|property|set|vector|^fin|extens|relation|^pi$',p):return 'Logic and foundations','Type formers and propositions'
    if re.search('helper|move_to_lib|prelude|init|/basic|snippet|scratch|temp|/sample',p):return 'Homotopy type theory','Auxiliary results and exploratory files'
    if main=='Spectral':return 'Algebraic topology','Other homotopy constructions'
    return 'Homotopy type theory','Other historical examples'
