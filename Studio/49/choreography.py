from sion_layers import *
step=2
edge=(0,0,90,83)
@pixels
def common(F):
 torso(F,(591,340),171,370,3.7,2.5,1.28,1.44)
@pixels
def main(F):
 X,Y=F.X,F.Y
 # Pin upper arm and the end of the ribbon passing underneath the lock.
 guard=sm(471,339,F.x+.38*np.maximum(0,F.y-494))
 F.bend(guard*Y(176,334),(486,203),(301,582),('wind',17,1.14),('trail',-7,2.3),rot=.82)
 F.move(guard*Y(237,537),('tip',-21,3),('bow',6,-5))
 F.move(F.oval(242,412,126,157,18),('late',-15,-15),('back',-5,-15))
 F.move(F.oval(459,600,47,109,28),('silk',-7,0))
def plume(F):
 X,Y=F.X,F.Y
 F.bend(X(620,820),(646,284),(1035,500),('back',-17.2,1.11),('late',8,2.65),rot=.82)
 F.move(X(707,1014),('wind',17,-16),('tip',0,-12))
 F.move(X(722,974)*Y(472,371),('trail',-5,-16),('bow',5,-9))
 F.move(X(721,942)*Y(480,604),('late',6,15),('wind',-7,4))
def prepare(S):
 if S.settings.get("clear_flare",True):
  from puppet import module
  module(S.path/"deglint.py").grade(S.base)
 front(S,1,3,198,294,plume,(0,0,184,188),'sunlit locks',lambda x,y:sm(579,623,x))
