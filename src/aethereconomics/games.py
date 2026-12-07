"""Bounded finite normal-form games and exact support geometry for 2x2."""
from __future__ import annotations
from itertools import product
from fractions import Fraction
import numpy as np
from pydantic import Field, model_validator
from .contracts import StrictModel, Number, Unit
from .engine import register


class NormalForm(StrictModel):
    row_payoffs: list[list[Number]] = Field(min_length=1,max_length=50)
    column_payoffs: list[list[Number]] = Field(min_length=1,max_length=50)

    @model_validator(mode="after")
    def shape(self):
        rows=len(self.row_payoffs); cols=len(self.row_payoffs[0])
        if not 1<=cols<=50 or len(self.column_payoffs)!=rows:
            raise ValueError("invalid payoff matrix dimensions")
        if any(len(r)!=cols for r in self.row_payoffs+self.column_payoffs):
            raise ValueError("payoff matrices must have the same rectangular shape")
        return self


def probability_interval(support, intercept, slope):
    # For own support, constrain the other player's probability.
    # No tolerance-based ties: input floats are the stated payoffs.
    if support=="mixed":
        if slope==0:
            return (Fraction(0),Fraction(1)) if intercept==0 else None
        root=-intercept/slope
        return (root,root) if 0<=root<=1 else None
    sign=1 if support=="first" else -1
    intercept*=sign; slope*=sign
    if slope==0:
        return (Fraction(0),Fraction(1)) if intercept>=0 else None
    root=-intercept/slope
    lo,hi=(max(Fraction(0),root),Fraction(1)) if slope>0 else (Fraction(0),min(Fraction(1),root))
    return (lo,hi) if lo<=hi else None


def support_intersection(interval,support):
    if interval is None: return None
    lo,hi=interval
    if support=="first":
        return [Fraction(1),Fraction(1),True,True] if lo<=1<=hi else None
    if support=="second":
        return [Fraction(0),Fraction(0),True,True] if lo<=0<=hi else None
    if hi<=0 or lo>=1: return None
    return [lo,hi,lo>0,hi<1]


def representative(interval):
    return (interval[0]+interval[1])/2


@register("normal_form_game","Pure Nash, strict dominance and 2x2 mixed equilibrium sets",
          NormalForm,"theory",{},{"row_payoffs":[[3,0],[5,1]],"column_payoffs":[[3,5],[0,1]]})
def normal_form_game(p,settings):
    A=np.asarray(p.row_payoffs,dtype=float); B=np.asarray(p.column_payoffs,dtype=float)
    pure=[]
    for i,j in product(range(A.shape[0]),range(A.shape[1])):
        if A[i,j]==A[:,j].max() and B[i,j]==B[i,:].max():
            pure.append([i,j])
    row_dominance=[[i,j] for i,j in product(range(A.shape[0]),repeat=2)
                   if i!=j and np.all(A[i,:]>A[j,:])]
    col_dominance=[[i,j] for i,j in product(range(A.shape[1]),repeat=2)
                   if i!=j and np.all(B[:,i]>B[:,j])]
    sets=[]; warnings=[]
    if A.shape==(2,2):
        a=[[Fraction(float(v)) for v in row] for row in A]
        b=[[Fraction(float(v)) for v in row] for row in B]
        r0=a[0][1]-a[1][1]; r1=a[0][0]-a[1][0]-r0
        c0=b[1][0]-b[1][1]; c1=b[0][0]-b[0][1]-c0
        for rs,cs in product(["first","second","mixed"],repeat=2):
            q=support_intersection(probability_interval(rs,r0,r1),cs)
            p0=support_intersection(probability_interval(cs,c0,c1),rs)
            if p0 is None or q is None: continue
            x,y=representative(p0),representative(q)
            row_values=[a[i][0]*y+a[i][1]*(1-y) for i in range(2)]
            col_values=[b[0][j]*x+b[1][j]*(1-x) for j in range(2)]
            residual=max(max(row_values)-(x*row_values[0]+(1-x)*row_values[1]),
                         max(col_values)-(y*col_values[0]+(1-y)*col_values[1]))
            if residual!=0:
                raise ValueError("exact mixed equilibrium certificate failed")
            sets.append({"row_support":rs,"column_support":cs,
                         "p_interval":[float(p0[0]),float(p0[1]),*p0[2:]],
                         "q_interval":[float(q[0]),float(q[1]),*q[2:]],
                         "exact_p_interval":[str(p0[0]),str(p0[1])],
                         "exact_q_interval":[str(q[0]),str(q[1])],
                         "representative":[float(x),float(y)],
                         "exact_representative":[str(x),str(y)],"unilateral_gain":0.,
                         "continuum":p0[0]!=p0[1] or q[0]!=q[1]})
        if any(x["continuum"] for x in sets):
            warnings.append("Nonunique equilibrium continuum; interval endpoints carry inclusion flags.")
    else:
        warnings.append("Mixed support enumeration is unsupported outside 2x2; pure equilibria are complete.")
    return {"pure_nash":pure,"row_strict_dominance":row_dominance,
            "column_strict_dominance":col_dominance,"mixed_supported":A.shape==(2,2),
            "equilibrium_sets":sets,"row_payoffs":A.tolist(),"column_payoffs":B.tolist()},warnings
