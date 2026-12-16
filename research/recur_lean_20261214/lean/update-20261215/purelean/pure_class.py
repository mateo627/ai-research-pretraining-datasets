"""Conservative subject tags for Lean snippets. A label is a search aid, never a correctness claim."""
import re
rules=[
('Category theory','Functors and natural transformations',r'CategoryTheory|Functor|NatTrans|Adjunction|Presheaf|\.Functor|IsLeftAdjoint|NatIso|MonoidalCategory|CommRingCat|Quiver|\.obj\.| ⥤ | ≅ | ≫ '),
('Algebraic geometry','Schemes and locally ringed spaces',r'AlgebraicGeometry|Scheme|LocallyRinged|PresheafedSpace|Spec\.|ProjectiveSpectrum'),
('Number theory','Modular arithmetic and congruences',r'ZMod|ModEq|[Mm]odular|[Cc]ongruen|Int\.emod|Nat\.mod|[Mm]odulus|∣| % '),
('Number theory','Prime numbers and divisibility',r'Nat\.Prime|\.Prime|Factorization|factorization|Prime|[Pp]rime|[Cc]oprime|Nat\.gcd|Nat\.lcm|IsPrimePow|[Dd]ivisor|[Dd]ivisible'),
('Number theory','Number fields and arithmetic',r'NumberField|Padic|adicNorm|Dedekind|LSeries|Zeta|Dirichlet|ClassGroup|Totient|\.totient|ArithmeticFunction|QuaternionAlgebra|Diophantine'),
('Graph theory','Graphs and connectivity',r'SimpleGraph|Digraph|[Gg]raph\.|[Hh]amiltonian|[Cc]oloring|Subgraph|[Ll]aplacian|[Cc]lique|Walk\.|[Bb]ipartite'),
('Probability','Distributions and random variables',r'ProbabilityTheory|ProbabilityMeasure|IsProbability|[Vv]ariance|[Ii]ndepFun|[Gg]aussian|[Mm]artingale|[Rr]andomVariable|[Dd]istribution|[Cc]ondExp'),
('Measure theory','Measurability and integration',r'MeasureTheory|Measurable|[Mm]easure|[Ii]ntegrable|[Ii]ntegral|[Aa]lmostEverywhere|AEMeasurable|[Ll]ebesgue| ∫ |[Vv]olume |[Ll]pSpace'),
('Analysis','Derivatives and smoothness',r'[Dd]eriv|[Dd]ifferentiable|[Cc]ontDiff|[Aa]nalyticAt|[Ss]moothManifold|[Jj]acobian'),
('Analysis','Series, limits and convergence',r'Tendsto|IsLimit|[Ss]ummable|[Tt]sum|HasSum|[Ll]imsup|[Ll]iminf|Asymptotics|[Cc]onverg|Cauchy|[Ss]eries| ∑\' |[Ii]sLittleO|[Ii]sBigO'),
('Geometry','Euclidean and affine geometry',r'Euclidean|[Tt]riangle|Euclid|Affine|[Cc]ircle|[Aa]ngle|[Ss]phere|[Cc]ollinear|[Pp]erpendicular|[Ii]sometry|[Oo]rthogonal|[Ss]implex|[Ss]egment'),
('Analysis','Norms, convexity and functional analysis',r'[Nn]ormed|[Bb]anach|[Hh]ilbertSpace|[Cc]onvex|InnerProduct|ContinuousLinear|[Ii]nnerProduct|[Ll]ipschitz|[Nn]ormSq|[Ii]sometry|‖'),
('Linear algebra','Matrices and linear maps',r'Matrix|[Mm]atrix|[Dd]et[ (]|Eigen|LinearMap|LinearEquiv|[Vv]ectorSpace|\.ker\b|[Ss]ubmodule|[Ff]inrank|Finsupp|LinearIndependent|Module\.Basis|[Ll]inearCombination| →ₗ| ≃ₗ|TensorProduct'),
('Abstract algebra','Polynomials and fields',r'Polynomial|[Pp]olynomial|Minpoly|[Nn]atDegree|minpoly|[Gg]alois|[Ii]sSplitting|[Ss]plittingField|FieldExtension|[Aa]lgebraic|FiniteField|[Aa]djoin|[Ss]eparable|[Mm]vPolynomial|[Ff]ieldHom|[Vv]aluation'),
('Abstract algebra','Groups, actions and symmetry',r'Subgroup|[Mm]ulAction|AddAction|[Gg]roupHom|[Gg]roup[ (]|[Mm]onoidHom|MulEquiv|[Ss]ubmonoid|FiniteGroup|[Gg]roupWithZero|[Ss]ylow|[Rr]epresentationTheory|[Ii]sCyclic|[Gg]roupTheory|Equiv\.Perm| →\* | ≃\* '),
('Abstract algebra','Rings, modules and ideals',r'[Ii]deal|[Rr]ingHom|[Cc]ommRing|[Cc]ommSemiring|[Ss]ubring|[Ss]emiring|[Ss]ubsemiring|[Ss]ubalg|[Aa]lgebra[ (]|[Rr]ing[ (]|IsLocalization|[Mm]odule |[Aa]lgHom|[Aa]lgEquiv|[Dd]ivisionRing| →\+\* '),
('Topology','Open sets, continuity and spaces',r'Topological|[Tt]opology|[Cc]ontinuous|[Cc]ompact|[Hh]ausdorff|[Hh]omeomorph|IsOpen|IsClosed|[Cc]losure|[Ff]ilter\.|[Mm]etricSpace|[Pp]athConnected|UniformSpace|[Nn]hds|𝓝'),
('Analysis','Elementary functions and inequalities',r'Real\.(?:log|exp|sqrt|sin|cos|tan)|[Cc]omplex\.|[Tt]rigonometric|[Ss]qrt|[Ll]ogarithm|[Pp]ositiveReal|Real\.rpow|\bsin\s|\bcos\s|\btan\s|√'),
('Combinatorics','Counting and finite sums',r'[Cc]ombinatorics|Nat\.choose|[Bb]inomial|[Mm]ultinomial|[Ff]actorial|[Pp]igeonhole|[Pp]ermutation|\.card\b|[Ff]inset\.sum|[Ff]inset\.prod| ∑ | ∏ |Fintype\.card|[Cc]atalan|[Ff]inset\.range'),
('Order theory','Partial orders and lattices',r'[Pp]artialOrder|[Ll]attice|[Ll]inearOrder|[Mm]onotone|[Aa]ntitone|IsLUB|IsGLB|[Ss]Sup|[Ss]Inf|IsGreatest|IsLeast|WellFounded|[Oo]rderIso|[Uu]pperBounds|[Ll]owerBounds|[Ss]emilattice| ⊓ | ⊔ | ⊥| ⊤'),
('Set theory','Sets and cardinality',r'[Ss]et\.|[Ss]et [A-Zα-ω]| ⊆ | ∪ | ∩ |Ordinal|Cardinal|[Ff]initeSet|[Ii]nfinite|[Cc]ardinal|[Ff]inset\b'),
('Computer science','Data types and algorithms',r'List |List\.|Array |ByteArray|[Ss]tring |[Vv]ector |BitVec|[Bb]itvector|HashMap|Option |[Bb]ool |[Ss]tack |Fin [nm0-9]|\.length|[Ss]ortBy|[Rr]everse|[Dd]ataStructure|Multiset|[Mm]apM '),
('Foundations','Logic and type theory',r'\bProp\b|Decidable|[Ss]ubtype|Quotient|[Nn]onempty|[Ss]ubsingleton|[Ee]quivalence|Function\.|[Ii]njective|[Ss]urjective|[Bb]ijective|[Cc]lassical|[Pp]redicate|[Ee]quivalent|[Nn]otation|[Ff]ormula'),
('Elementary mathematics','Real and complex arithmetic',r'\bReal\b|ℝ|ℂ|\bComplex\b|ℚ|\bRat\b'),
('Elementary mathematics','Natural and integer arithmetic',r'\bNat\b|ℕ|ℤ|\bInt\b'),
]
compiled=[(a,b,re.compile(c))for a,b,c in rules]
def classify(txt):
    for i,(a,b,r)in enumerate(compiled):
        if r.search(txt):return i
    return len(compiled)
def subject(i):
    if i<len(rules):return rules[i][:2]
    return 'Mathematics','Unresolved topic'
if __name__=='__main__':print(len(compiled))
