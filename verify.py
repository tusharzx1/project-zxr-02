from bridge import *
m=Mission();link=Bridge()
try:
 view=link.rover.pose.get(timeout=1)
 for _ in range(6):
  link.update(m);time.sleep(.55)
  print('sent',xy(m.p),'received',view.translation_dict(),flush=True)
  m.step()
 link.update(Mission())
finally:link.cw.disconnect()
