import * as T from 'three';
import {GLTFLoader} from './vendor/loaders/GLTFLoader.js';
const viewport=document.querySelector('#viewport'), renderer=new T.WebGLRenderer({antialias:true}), scene=new T.Scene(),camera=new T.PerspectiveCamera(44,1,.03,600);
camera.up.set(0,0,1);scene.background=new T.Color(0x88a2af);scene.fog=new T.FogExp2(0x88a2af,.007);
renderer.setPixelRatio(Math.min(1.5,devicePixelRatio));renderer.toneMapping=T.ACESFilmicToneMapping;renderer.toneMappingExposure=1.15;
viewport.appendChild(renderer.domElement);
const sun=new T.DirectionalLight(0xfff5de,3.2);sun.position.set(7,-12,18);scene.add(sun,new T.HemisphereLight(0xffffff,0xadb5b9,1.75));
const loader=new GLTFLoader(),models={},names={field:'Field',rover:'Scout',drone:'Drone',wire:'Wire',grip:'Grip',reach:'Reach',fall:'Rock',sample:'Sample'};
await Promise.all(Object.entries(names).map(async ([n,file])=>{
 const obj=(await loader.loadAsync('/'+file+'.glb')).scene;scene.add(obj);models[n]=obj;
 obj.traverse(m=>{if(m.isMesh){m.material.metalness=Math.min(.45,m.material.metalness);m.material.side=T.DoubleSide}})
}));
const tether=new T.Mesh(new T.CylinderGeometry(.025,.025,1,10),new T.MeshBasicMaterial({color:0xffb73e}));tether.rotation.x=Math.PI/2;scene.add(tether);models.wire.visible=false;
const disc=new T.Mesh(new T.RingGeometry(59.5,60,96),new T.MeshBasicMaterial({color:0x62ffce,side:T.DoubleSide}));scene.add(disc);
const grid=new T.GridHelper(230,23,0x537079,0x537079);grid.rotation.x=Math.PI/2;grid.position.z=-.16;scene.add(grid);
const shadow=new T.Mesh(new T.CircleGeometry(3,32),new T.MeshBasicMaterial({color:0x060f19,opacity:.45,transparent:true}));scene.add(shadow);
let first=true,aim=new T.Vector3(),clock=new T.Clock();
function frame(){
 requestAnimationFrame(frame);const s=window.survey;if(!s)return;
 let a=first?1:1-Math.exp(-12*Math.min(.1,clock.getDelta()));
 const w=viewport.clientWidth,h=viewport.clientHeight;
 if(renderer.domElement.width!==Math.floor(w*renderer.getPixelRatio())||renderer.domElement.height!==Math.floor(h*renderer.getPixelRatio())){renderer.setSize(w,h,false);camera.aspect=w/h;camera.updateProjectionMatrix()}
 for(const [k,p] of Object.entries(s.poses)){
  const o=models[k];o.position.lerp(new T.Vector3(...p.slice(0,3)),k==='fall'?1:a);
  o.quaternion.slerp(new T.Quaternion().setFromEuler(new T.Euler(...p.slice(3),'ZYX')),a)
 }
 const r=models.rover.position,d=models.drone.position,g=models.grip.position;
 shadow.position.set(r.x,r.y,-.12);
 let len=Math.max(.01,d.z-2.17);tether.scale.y=len;tether.position.set(d.x,d.y,1.98+len/2);tether.visible=len>.2;
 disc.visible=s.phase==='Aerial survey';disc.position.set(r.x,r.y,.15);
 let target=r.clone().add(new T.Vector3(0,0,2)),off=new T.Vector3(9,-12,7);
 if(s.phase==='Aerial survey'||window.mode==='air'){target=r.clone();off.set(0,-.1,Math.max(12,d.z*4));}
 else if(s.phase==='Launch'||s.phase==='Reel in'){target.z=5;off.set(11,-16,6)}
 else if(s.phase!=='Drive'){target=g.clone();off.set(1.8,-3.5,1.22)}
 if(window.mode==='wide'){target.set(0,0,0);off.set(0,-20,205)}
 if(window.mode==='chase'){target=r.clone().add(new T.Vector3(0,0,1.7));off.set(8,-11,6)}
 aim.lerp(target,a);camera.position.lerp(target.clone().add(off),a);camera.lookAt(aim);renderer.render(scene,camera);first=false
}
document.querySelector('#loading').remove();frame()
