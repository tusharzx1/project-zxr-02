from mission import *
from bridge import xy
class Survey(Mission):
 def __init__(self,seed=42,adaptive=True):
  super().__init__(seed,adaptive)
  self.alt=0;self.scan=[];self.picked=False;self.arm=0;self.phase='Drive';self.counter=0;self.scouted=False;self.heading=-math.pi/2
 def transition(self,phase):
  self.phase=phase;self.counter=0;self.event=phase
 def step(self):
  if self.status!='running':return
  self.event='';self.counter+=1
  if self.phase=='Drive':
   if not self.scouted and len(self.path)>=self.block_at and self.pilot.route:
    self.block();self.transition('Launch');return
   if self.p==SITES[0] and not self.picked:
    self.heading=0;self.transition('Lower arm');return
   super().step()
   if self.status=='complete' and self.picked:self.event='Sample delivered to base'
  elif self.phase=='Launch':
   self.alt=min(9,self.counter*.75)
   if self.alt>=9:self.transition('Aerial survey')
  elif self.phase=='Aerial survey':
   if self.counter==1:
    self.scan=sorted(q for q in self.walls if math.dist(self.p,q)<=6)
    if self.adaptive:self.pilot.known.update(self.scan)
    self.event=f'Drone mapped {len(self.scan)} obstacles'
   if self.counter>=6:self.transition('Reel in')
  elif self.phase=='Reel in':
   self.alt=max(0,9-self.counter*.75)
   if self.alt==0:self.scouted=True;self.transition('Drive')
  elif self.phase=='Lower arm':
   self.arm=min(1,self.counter/12)
   if self.arm>=1:self.transition('Acquire')
  elif self.phase=='Acquire':
   if self.counter==3:
    if math.dist(self.poses()['grip'][:3],self.poses()['sample'][:3])>.38:
     self.status='missed';return
    self.picked=True;self.event='Sample retained'
   if self.counter>=6:self.transition('Lift sample')
  elif self.phase=='Lift sample':
   self.arm=max(0,1-self.counter/12)
   if self.arm==0:self.transition('Drive')
 def poses(self):
  x,y=xy(self.p);yaw=math.pi/2-self.heading
  def at(f,z,roll=0):
   return [x+math.cos(self.heading)*f,y-math.sin(self.heading)*f,z,roll,0,yaw]
  angle=(1-self.arm)*math.pi/2
  forward=3.29+1.98*math.sin(angle);height=2.42-1.98*math.cos(angle)
  return dict(rover=at(0,0),drone=at(-1.14,2.311+self.alt),wire=at(-1.14,2.10+self.alt),
   grip=at(forward,height),reach=at(forward,height,-angle),
   sample=at(forward+.22,height-.28) if self.picked else [xy(SITES[0])[0]+3.51,xy(SITES[0])[1],.16,0,0,0],
   fall=[*xy(self.boulder),0,0,0,0] if self.boulder else [0,0,-15,0,0,0])
 def state(self):
  poses=self.poses()
  
  return super().state()|dict(alt=self.alt,phase=self.phase,picked=self.picked,scan=self.scan,poses=poses)
def trials():
 results=[]
 for seed in range(100):
  m=Survey(seed)
  for _ in range(320):
   if m.status!='running':break
   last=m.p;m.step()
   assert m.p not in m.walls and dist(last,m.p)<=1 and 0<=m.alt<=9
   if m.alt:assert m.p==last
  results.append(m)
 print(json.dumps(dict(complete=sum(m.status=='complete' for m in results),samples=sum(m.picked for m in results),classified=sum(r['flag']==m.truth[r['site']] for m in results for r in m.reports),total=sum(len(m.reports) for m in results),runs=100)))
if __name__=='__main__':trials()

