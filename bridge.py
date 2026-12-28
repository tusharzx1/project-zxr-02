"""Private kinematic Playground scene. No real robot or paid physics runtime."""
import os,json,time,math
from pathlib import Path
from mission import Mission,STEP,HOME
HERE=Path(__file__).resolve().parent
STORE=HERE/'.scene.json'
def xy(p):return (p[0]-11)*STEP,(7-p[1])*STEP
def client():
 from cyberwave import Cyberwave
 import localkey;localkey.load();cw=Cyberwave()
 cw.affect('playground')
 return cw
