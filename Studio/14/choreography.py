# Keeping the hand on the shoulder as the collar settles.
edge=(55,100,76,151)
from support import torso
from locks import collar_lock
def common(F):
 torso(F,(551,415),300,421,2.36,1.08,.78)
def main(F):
 X,Y,O=F.X,F.Y,F.oval
 # The innermost tips sit on the white sleeve and are not allowed to
 # pull it. The loose strand springs between temple and fingertips.
 arc=X(248,117)*Y(151,363)*Y(546,439)
 F.move(arc,('wind',-17,1),('tip',5,-5))
 F.move(O(176,375,58,145,19)*arc,('late',8.4,.37))
 if not F.scene.settings.get('split_rear'):
  air=X(788,927)*Y(427,312)+X(934,1024)*Y(401,483)
  F.bend(air,(785,152),(967,603),('back',-6.3,1.13),('trail',-5,2.26),rot=.52)
  F.move(O(913,318,119,136,-19)*air,('wind',14,-12),('trail',-8,5))
 F.move(O(557,146,204,157),('back',-3,-1),('late',1.2,.55))
def prepare(S):
 collar_lock(S)
 if S.settings.get('split_rear'):
  from backwind import bind
  bind(S)
 S.lip=(575,396,24,-.10)
 S.eye([(358,261),(368,247),(396,234),(432,233),(475,240),(490,252),(513,282),(495,278),(494,329),(419,347),(405,345),(386,327),(367,293)],
  [(357,263),(432,245),(504,275)],73,['ac8587','fff8f9'],'1b202d',
  pupil=(432,295,57,58),rim=3.,span=.78,offset=.01,hair=[17],cover_paint=[([(357,251),(368,245),(381,292),(359,274)],'565c78')],shade=(493,240,452,347,10))
 S.eye([(603,265),(622,223),(664,205),(698,202),(728,210),(749,225),(734,257),(720,304),(705,315),(620,314),(617,269)],
  [(605,263),(677,217),(750,226)],73,['fff9f7','fffafd'],'171c32',
  outer=1,pupil=(674,263,51,57),rim=3.,span=.78,offset=-.04,hair=[17],cover_paint=[([(724,201),(759,215),(744,259),(733,266)],"9db3d3")])
