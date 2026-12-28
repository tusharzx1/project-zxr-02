"""Discrete survey plant and observation-only controller. All distances in metres."""
import heapq, math, random, json
from statistics import mean
W,H=23,15
HOME=(2,7)
SITES=[(9,3),(19,3),(19,12),(9,11)]
STEP=10
D=[(1,0),(0,1),(-1,0),(0,-1)]
def inside(p):return 0<=p[0]<W and 0<=p[1]<H
def dist(a,b):return abs(a[0]-b[0])+abs(a[1]-b[1])
def field(seed):
 r=random.Random(seed)
 walls={(x,y) for x in (6,14) for y in range(H) if y not in (1,7,13)}
 walls.update((x,7) for x in range(10,22) if x not in (14,18))
 for _ in range(20):
  p=(r.randrange(1,W-1),r.randrange(2,H-2))
  if p[0] not in (5,6,7,13,14,15) and p[1]!=7 and min(dist(p,q) for q in SITES+[HOME])>1:walls.add(p)
 return walls
def plan(start,goal,blocked):
 q=[(0,0,start)];cost={start:0};parent={}
 while q:
  _,g,p=heapq.heappop(q)
  if g!=cost[p]:continue
  if p==goal:
   route=[]
   while p!=start:route.append(p);p=parent[p]
   return route[::-1]
  for dx,dy in D:
   v=(p[0]+dx,p[1]+dy)
   if inside(v) and v not in blocked and g+1<cost.get(v,1e9):
    cost[v]=g+1;parent[v]=p;heapq.heappush(q,(g+1+dist(v,goal),g+1,v))
 return None

# Simulated reflectance, conductivity and temperature residuals
def sample(r,label,noise=.16):
 return [round(r.gauss(m,noise),3) for m in ((.28,.27,.36),(.65,.58,.5))[label]]
train=random.Random(518)
BANK=[(sample(train,i%2),i%2) for i in range(240)]
def classify(v):
 return sum(y for d,y in sorted((math.dist(v,x),y) for x,y in BANK)[:11])/11
def inspect(r,label):
 readings=[];score=.5
 for _ in range(5):
  readings.append(sample(r,label,.29))
  score=classify([mean(c) for c in zip(*readings)])
  if len(readings)>=2 and abs(score-.5)>.32:break
 return dict(vote=round(score,3),samples=len(readings),flag=score>=.5,readings=readings)

class Pilot:
 def __init__(self):
  self.known=set();self.goals=SITES.copy();self.route=[];self.replans=0
 def decide(self,p,observed):
  self.known.update(observed)
  if p in self.goals:self.goals.remove(p)
  changed=bool(set(self.route)&self.known)
  if changed:self.replans+=1
  if not self.route or changed:
   paths=[path for goal in self.goals or [HOME] if (path:=plan(p,goal,self.known)) is not None]
   self.route=min(paths,key=len,default=[])
  return changed
class Mission:
 def __init__(self,seed=42,adaptive=True):
  self.seed=seed;self.r=random.Random(seed+123);self.pilot=Pilot();self.walls=field(seed)
  self.truth=[0,0,1,1];self.r.shuffle(self.truth)
  self.path=[HOME];self.p=HOME;self.reports=[];self.event='Departing base';self.status='running'
  self.boulder=None;self.adaptive=adaptive;self.heading=0;self.contacts=0;self.block_at=3+seed%7
  if not adaptive:self.pilot.known=set(self.walls)
 def block(self):
  for v in self.pilot.route[1:]:
   if v not in SITES+[HOME] and v not in self.walls and dist(v,self.p)<=4 and not self.boulder:
    self.boulder=v;self.walls.add(v);return True
  return False
 def step(self):
  if self.status!='running':return
  self.event=''
  if len(self.path)==self.block_at:self.block()
  x,y=self.p;obs=set()
  for dx,dy in D:
   for i in range(1,5):
    q=x+i*dx,y+i*dy
    if q in self.walls:obs.add(q);break
  if self.p in SITES and self.p in self.pilot.goals:
   i=SITES.index(self.p);result=inspect(self.r,self.truth[i])
   self.reports.append(dict(site=i,**result));self.event=f"Station {i+1} • "+('anomaly' if result['flag'] else 'normal')
  if self.pilot.decide(self.p,obs if self.adaptive else set()):self.event='Route blocked • new path calculated'
  if self.p==HOME and not self.pilot.goals:self.status='complete';self.event='All samples returned';return
  if not self.pilot.route or len(self.path)>250:self.status='stopped';return
  if self.reports and self.p==SITES[self.reports[-1]['site']] and self.event.startswith('Station'):return
  q=self.pilot.route.pop(0)
  if q in self.walls:self.status='blocked';return
  self.heading=math.atan2(q[1]-y,q[0]-x)
  self.p=q;self.path.append(q)
 def state(self):
  return dict(seed=self.seed,walls=sorted(self.walls),known=sorted(self.pilot.known),path=self.path,route=self.pilot.route,sites=SITES,reports=self.reports,status=self.status,event=self.event,heading=self.heading,replans=self.pilot.replans,block=self.boulder,metres=(len(self.path)-1)*STEP)
def run(seed,adaptive=True):
 m=Mission(seed,adaptive)
 for _ in range(300):
  if m.status!='running':break
  p=m.p;m.step()
  assert dist(p,m.p)<=1 and m.p not in m.walls
 return m
if __name__=='__main__':
 a=[run(i) for i in range(100)]
 reports=[r['flag']==m.truth[r['site']] for m in a for r in m.reports]
 print(json.dumps(dict(seeds=100,complete=sum(m.status=='complete' for m in a),static_map_complete=sum(run(i,False).status=='complete' for i in range(100)),correct=sum(reports),inspections=len(reports),mean_m=mean(m.state()['metres'] for m in a),replans=mean(m.pilot.replans for m in a)),indent=2))

