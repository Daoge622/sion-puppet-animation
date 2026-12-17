from sidewind import *
edge=(0,62,0,0)
step=2
@pixels
def common(F):
 h=F.Y(324,196)
 # Hands, mug, elbows and table share a stationary contact.
 F.move(F.Y(535,379),('breath',.43,3.6),('lean',2.2,.0))
 F.turn(h,(558,296),('turn',1.24))
 F.move(h,('head',.43,1.66),('blink',0,.26))
@pixels
def main(F):
 F.move(F.oval(603,490,40,68,10),('silk',2.4,.36))
 F.move(F.oval(511,476,30,83,17),('silk',-2.1,.17))
def prepare(S):
 pair(S,(-.26,-.19))
 lip(S,565,256,11,-.12)
 for side in [-1,1]:
  r=side>0
  fence=guide([(155,693),(328,727),(474,765),(605,766)] if r else [(168,368),(292,353),(454,344),(604,354)],r)
  follow=bank(side,(683 if r else 369,149),(861 if r else 277,578),.92 if r else .83)
  def gate(x,y,fence=fence):return np.minimum(fence(x,y),4*(599-y))
  def swing(F,follow=follow):
   # The table hides the tips. Fade only vertical motion at its edge.
   from motion import Field
   follow(F)
  rear(S,1,2,gate,176,261,swing,'trailing' if r else 'lead',(0,0,0,159))
  # Put the table back in front of the hair.
  ref=read(S.path/'original.png')
  S.base[598:]=ref[598:]
  plate=S.rear[-1][1]
  # Trace through the last visible hair pixels past the occluder.
  for row in range(598,640):
   plate[row]=np.roll(plate[596],round((row-596)*(.34 if r else -.04)),axis=0)
  plate[596:, :200]=0
  plate[596:, 979:]=0
