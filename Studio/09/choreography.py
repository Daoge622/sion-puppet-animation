# Between shadow and light. Wind gathers on screen left before the tips settle.
edge=(62,93,68,170)
from locks import close_head,outer,collar_lock
def common(F):
 close_head(F,False)
def main(F):
 outer(F,False)
def prepare(S):
 collar_lock(S)
 if S.settings.get('split_rear'):
  from backwind import bind
  bind(S)
 S.lip=(530,434,33,0.)
 S.eye([(306,290),(321,272),(353,260),(396,257),(433,265),(460,285),(478,305),(451,301),(456,339),(390,353),(360,357),(345,348),(330,316)],
  [(310,294),(391,267),(471,301)],51,['eed5de','fff1f1'],'19172d',width=1.10,
  pupil=(396,313,56,43),hair=[17],span=.74,offset=.02,cover_paint=[([(304,282),(319,270),(328,318),(308,313)],"747e9f")])
 S.eye([(579,304),(604,272),(636,256),(690,253),(717,259),(752,285),(731,303),(716,323),(697,347),(676,349),(600,339),(609,305)],
  [(585,300),(666,263),(749,286)],51,['fdeef0','c79fae'],'17152a',width=1.05,outer=1,
  pupil=(665,306,55,42),hair=[17],span=.74,offset=-.05,cover_paint=[([(722,254),(762,261),(743,315),(725,313)],"838bac")])
 from plates import glint
 glint(S)
