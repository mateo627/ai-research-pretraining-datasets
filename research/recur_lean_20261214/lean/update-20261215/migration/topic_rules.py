"""Navigation labels for declaration and import alignments from the Mathlib module hierarchy."""
import re
LABELS={
'Algebra':'Abstract algebra','AlgebraicGeometry':'Algebraic geometry','AlgebraicTopology':'Algebraic topology','Analysis':'Analysis','CategoryTheory':'Category theory','Combinatorics':'Combinatorics','Computability':'Computer science','Control':'Computer science','Data':'Computer science','Deprecated':'Theorem proving','Dynamics':'Control, dynamics and robotics','FieldTheory':'Abstract algebra','Geometry':'Geometry','GroupTheory':'Abstract algebra','InformationTheory':'Information and coding theory','Init':'Logic and foundations','Lean':'Theorem proving','LinearAlgebra':'Linear algebra','Logic':'Logic and foundations','Mathport':'Theorem proving','MeasureTheory':'Measure theory','ModelTheory':'Logic and foundations','NumberTheory':'Number theory','Order':'Order theory','Probability':'Probability','RepresentationTheory':'Abstract algebra','RingTheory':'Abstract algebra','SetTheory':'Set theory','Tactic':'Theorem proving','Testing':'Theorem proving','Topology':'Topology','Util':'Computer science','Condensed':'Category theory','Computable':'Computer science','Archive':'Mathematics','Counterexamples':'Mathematics'
}
def words(s):
    t=re.sub(r'(?<=[a-z0-9])(?=[A-Z])|(?<=[A-Z])(?=[A-Z][a-z])',' ',s).replace('_',' ').strip()
    return t[:1].upper()+t[1:]
def topic(path):
    x=path.removesuffix('.lean').replace('/','.').split('.') if path else []
    if x and x[0]in ('Mathlib','Mathbin','src'):x=x[1:]
    if not x:return 'Theorem proving','Porting metadata'
    first=x[0];area=LABELS.get(first,'Mathematics')
    second=x[1]if len(x)>1 else ''
    third=x[2]if len(x)>2 else ''
    if first=='Data':
        area={
         'Nat':'Elementary mathematics','Int':'Elementary mathematics','PNat':'Elementary mathematics','Rat':'Elementary mathematics','NNRat':'Elementary mathematics','Real':'Elementary mathematics','Complex':'Elementary mathematics','ZMod':'Number theory','Polynomial':'Abstract algebra','Finsupp':'Linear algebra','DFinsupp':'Linear algebra','Matrix':'Linear algebra','Set':'Set theory','Finset':'Combinatorics','Multiset':'Combinatorics','Fintype':'Combinatorics','ENNReal':'Measure theory','NNReal':'Measure theory','EReal':'Measure theory','Rel':'Logic and foundations','Prod':'Logic and foundations','Sum':'Logic and foundations','Quot':'Logic and foundations','Cardinal':'Set theory','Ordmap':'Computer science','Sym':'Combinatorics','Part':'Logic and foundations','SetLike':'Set theory','PowerSeries':'Abstract algebra','MvPolynomial':'Abstract algebra','QPF':'Category theory','Venn':'Set theory'
        }.get(second,area)
    if first=='Combinatorics'and second in ('SimpleGraph','Graph','Quiver','Digraph','Multigraph'):area='Graph theory'
    if first=='Analysis'and second in ('Calculus','SpecialFunctions','Normed','Convex','InnerProductSpace')and third not in ('','Basic','Defs','Lemmas','Operations'):
        return area,words(second)+' · '+words(third)
    if first=='Geometry'and second=='Manifold'and third not in ('','Basic','Defs','Lemmas'):return area,'Manifolds · '+words(third)
    if first=='Tactic':return area,'Tactics · '+words(second or 'general')
    if first=='Archive':return area,'Archive · '+words(second or 'general')
    if first=='Counterexamples':return area,'Counterexamples'
    labels={'Nat':'Natural numbers','Int':'Integer arithmetic','Rat':'Rational numbers','Real':'Real numbers','Complex':'Complex numbers','ZMod':'Modular arithmetic','Finset':'Finite sets','Fintype':'Finite types','Multiset':'Multisets','Finsupp':'Finitely supported functions','Matrix':'Matrices','List':'Lists','Set':'Sets','Vector':'Vectors','ENNReal':'Extended nonnegative reals','NNReal':'Nonnegative reals','EReal':'Extended reals'}
    plain=labels.get(second,words(second))
    if second in ('','Defs','Basic','Lemmas','Main','Misc','Init','Core','Prelude','Notation','Instances','Default','Operations','Extra','All'):
        return area,words(first)+' · '+(plain or 'General')
    if first in ('Algebra','FieldTheory','GroupTheory','RingTheory','RepresentationTheory','Logic','ModelTheory','Order','Control','Computability','Lean','Init','Probability'):
        return area,words(first)+' · '+plain
    return area,plain or words(first)
