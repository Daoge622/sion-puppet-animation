import portrait as p
edge=(0,101,0,166)
step=3
def common(F):p.parent(F,False)
def main(F):p.blouse(F,False)
def prepare(S):
 p.fans(S,False)
 S.lip=(566,267,5.3,.0)
 S.eye([(470,190),(485,183),(526,183),(541,190),(546,200),(534,213),(536,228),(508,237),(490,233),(476,211)],
  [(471,191),(507,186),(542,196)],40,['d8af9b','fbebdf'],'32202a',
  pupil=(506,207,25,21),hair=[17],rim=2.2,span=.78,offset=.055)
 S.eye([(595,193),(609,184),(648,183),(667,190),(662,212),(652,231),(635,239),(605,232),(602,214)],
  [(597,196),(631,187),(665,190)],41,['f5ded1','f9e6df'],'2a1922',
  pupil=(631,208,25,22),hair=[17],rim=2.1,span=.80,outer=1,offset=-.037)
 # Retain the almost single-pixel taper of the bang over the outer eyelid.
 import numpy as np
 a=S.eyes[-1];l,t,w,h=a.box
 yy,xx=np.mgrid[t:t+h,l:l+w]*.5+.25
 edge=np.interp(yy,[209,217,224,230,238],[655.5,653.,651.2,648.7,644.6])
 keep=(xx>edge-.9)&(yy>209)
 a.hair[keep]=a.orig[keep,:3];a.cover[keep]=1.
