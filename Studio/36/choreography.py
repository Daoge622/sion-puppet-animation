from sidewind import *
step=2
edge=(0,0,0,53)
@pixels
def common(F):parent(F,(617,347),3.5)
@pixels
def main(F):
 # Blouse does not follow the gust. Only the tapered ribbon ends flutter.
 F.move(F.oval(528,589,28,120,8),('silk',-3.4,.65),('hem',1.5,.0))
 F.move(F.oval(576,590,25,115,3),('silk',-2.4,.33))
def prepare(S):
 pink(S,1,3,(.19,.11))
