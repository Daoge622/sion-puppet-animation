"""White dress beneath two suspended cuffs. Rest coordinates are source pixels."""
from sidewind import *
from ribbon import lift
from puppet import module
step=3
edge=(0,0,0,76)
@pixels
def common(F):
 F.move(F.Y(955,765),('breath',.83,5.2),('lean',3.5,0))
 F.turn(F.Y(689,482),(929,637),('turn',1.36),('head',-.26))
 F.move(F.Y(694,457),('head',.86,3.2),('blink',0,.44))
@pixels
def main(F):
 X,Y=F.X,F.Y
 # Fan out from the gathered top, never pull through the forearms.
 l=X(805,460)*Y(785,1087)
 r=X(961,1241)*Y(881,1130)
 F.bend(l,(784,825),(342,1167),('dress',9.6,1.01),('hem',5.8,2.15),rot=.84)
 F.move(l,('hem',-34,-17),('puff',-12,-4))
 F.bend(r,(945,864),(1327,1175),('dress',-10.8,1.12),('cuff',-5.2,2.37),rot=.83)
 F.move(r,('hem',26,-19),('puff',13,-4))
 # Crosswind runs through the inner pleats after the outer sweep.
 F.move(Y(911,1196)*X(323,661)*X(1355,1109),('silk',38,-5),('hem',18,6))
 F.move(X(738,532)*X(377,587)*Y(845,1139),('silk',-28,-22),('cuff',-14,0))
 F.move(X(914,1117)*X(1307,1124)*Y(917,1166),('silk',8,20),('puff',13,-19))
 F.move(F.oval(864,1035,75,150),('silk',-12,-1),('hem',-5,-4))
def left(F):
 # Lock turns left under the temple, then hooks back over the ruffle.
 w=F.Y(454,635)*F.X(707,510)
 lift(F,[(423,815),(553,697),(652,584),(754,514),(857,518),(929,530),(973,573)],[('wind',18.8,1.16),('trail',9.3,2.5)],w)
 F.move(w*F.Y(492,926),('tip',-32,-22),('late',14,7))
 F.move(F.X(595,388)*F.Y(516,826),('back',-23,-29),('late',-13,-8))
def right(F,weight=1):
 w=weight*F.Y(480,787)*np.maximum(F.X(1161,1282),F.Y(843,1029))
 lift(F,[(474,1113),(638,1115),(743,1139),(856,1201),(958,1261),(1086,1300),(1199,1273)],[('back',-18,1.04),('late',10.6,2.38)],w)
 F.move(w*F.Y(725,1165),('tip',39,-11),('wind',21,-17))
def loop(F):
 # An independent arc beyond the narrow channel of transparent pixels.
 w=F.Y(814,1010)
 right(F,1-w)
 lift(F,[(604,1167),(774,1278),(918,1408),(1033,1439),(1120,1401),(1199,1393)],[('wind',-23,1.15),('trail',10,2.47)],w)
 F.move(w*F.Y(573,1019),('back',35,-15),('late',29,-9))
def front(F):
 w=F.Y(692,835)
 lift(F,[(697,1006),(796,950),(849,954),(944,1052),(1006,1123),(1055,1130),(1090,1070)],[('tip',-20,1.22),('late',11.5,2.41)],w)
 F.move(w*F.Y(757,1010),('wind',31,-10),('trail',16,-7))
 F.move(w*F.X(1022,925),('late',-14,3))
def prepare(S):
 module(S.path/'separate.py').plates(S,left,right,loop,front)
 pair(S,(.27,.28));lip(S,939,606,22,.32)
