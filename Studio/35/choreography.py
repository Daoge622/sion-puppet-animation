from standing import *
small=False
edge=(68,0,0,66)
step=2
@pixels
def common(F):stand(F,small)
@pixels
def main(F):free(F,small)
def prepare(S):
 turn(S,small)
 # The tapered end is fully carried by the rear cascade at the crop.
 S.base[620:,195:240,3]=0
