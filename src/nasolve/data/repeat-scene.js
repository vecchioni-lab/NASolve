function drawScene(view){
 const {canvas,sel,groups,show,cloud}=view;
 const ctx=canvas.getContext('2d'),w=canvas.clientWidth,h=canvas.clientHeight,ratio=Math.min(devicePixelRatio||1,2.5);
 canvas.width=Math.round(w*ratio);canvas.height=Math.round(h*ratio);ctx.setTransform(ratio,0,0,ratio,0,0);
 const ca=Math.cos(az),sa=Math.sin(az),cb=Math.cos(tilt),sb=Math.sin(tilt);
 const anchor=focus&&show.length?show.flatMap(r=>[r.a,r.b]):cloud;
 const center=average(anchor), distance=spanOf(anchor,center);
 const radius=focus&&show.length?Math.max(10,distance+6):Math.max(...views.map(p=>p.radius||0),1);
 const scale=.472*Math.min(w,h)*zoom/radius;
 function project(v){
   const x=v[0]-center[0],y=v[1]-center[1],z=v[2]-center[2];
   const q=x*sa+y*ca;
   return [w/2+scale*(x*ca-y*sa),h/2-scale*(q*cb-z*sb),q*sb+z*cb];
 }
 function line(a,b,c,size,alpha=1,dash=[]){
   ctx.save();ctx.beginPath();ctx.moveTo(a[0],a[1]);ctx.lineTo(b[0],b[1]);ctx.strokeStyle=c;
   ctx.lineWidth=size;ctx.globalAlpha=alpha;ctx.setLineDash(dash);ctx.lineCap='round';ctx.stroke();ctx.restore();
 }
 function dot(p,r,c,edge,border=1){
   ctx.beginPath();ctx.arc(p[0],p[1],r,0,2*Math.PI);ctx.fillStyle=c;ctx.fill();
   if(edge){ctx.lineWidth=border;ctx.strokeStyle=edge;ctx.stroke()}
 }
 function tag(p,txt,bg,fg='#fff',offset=0){
   ctx.save();ctx.font='bold 12px -apple-system,BlinkMacSystemFont,sans-serif';ctx.textAlign='center';ctx.textBaseline='middle';
   const l=ctx.measureText(txt).width+13, x=Math.max(l/2+3,Math.min(w-l/2-3,p[0])),y=Math.max(12,Math.min(h-12,p[1]+offset));
   ctx.beginPath();ctx.roundRect(x-l/2,y-10,l,20,5);ctx.fillStyle=bg;ctx.fill();ctx.strokeStyle='#fff';ctx.lineWidth=1.5;ctx.stroke();ctx.fillStyle=fg;ctx.fillText(txt,x,y+.5);ctx.restore();
 }
/*__UNDERLAY__*/ const size=Math.max(.83,Math.min(1.65,w/460)),layers=[];
 for(const segment of view.segments){
   const from=project(segment[0]),to=project(segment[1]);
   layers.push({from,to,z:(from[2]+to[2])/2,arm:segment[2],type:segment[3]})
 }
 for(const s of sel.sites){const p=project(s.C1); layers.push({p,z:p[2],arm:s.arm,type:s.paired?'sugar':'tip'})}
 layers.sort((a,b)=>a.z-b.z);
 for(const row of layers){
   const front=Math.max(.29,Math.min(1,.79+row.z/Math.max(1,view.radius)*.51));
   const c=hues[row.arm], picked=mode!=='joins'||groups[joint].includes(row.arm);
   const intensity=front*(picked?1:.52);
   if(row.p){
     ctx.globalAlpha=intensity;
     if(row.type==='tip')dot(row.p,3.7*size,'#ffdf81',c,1.7);
     else dot(row.p,2.3*size,c,'#fff',.5);
     ctx.globalAlpha=1;
   }else if(row.type==='rung'){
     line(row.from,row.to,c,1.65*size,intensity*.54)
   }else{
     line(row.from,row.to,'#fff',5.1*size,intensity*.92);
     line(row.from,row.to,c,3.05*size,intensity);
   }
 }
/*__PICK__*/ if(mode==='joins'){
   for(const lineRow of view.crossings){
     if(groups[joint].includes(lineRow.u)&&groups[joint].includes(lineRow.v))continue;
     line(project(lineRow.a),project(lineRow.b),'#405f77',1.35,.57,[3,4]);
   }
 }
 if(mode==='tips'||mode==='paired'){
   const seen=new Set();
   for(const c of view.hits){
     const spot=project(average(c.xyz)), k=[Math.round(spot[0]/5),Math.round(spot[1]/5)].join('/');
     if(seen.has(k))continue;
     seen.add(k);dot(spot,4.8,c.distance_A<1.2?'#b3214a':'#e28b16','#fff',1.3)
   }
 }
 const projected=show.map(edge=>[project(edge.a),project(edge.b)]);
 projected.forEach(([a,b],i)=>{
   const c=show[i].color;
   line(a,b,'#fff',5.5);line(a,b,c,3,1,[5,4]);
   dot(a,5.7,c,'#fff',2.1);dot(b,5.9,'#fff',c,3)
 });
 show.forEach((edge,i)=>{
   const [a,b]=projected[i],c=edge.color,mid=average([a,b]);
   if(show.length>1){
     const [s,t]=projected[0], dx=t[0]-s[0],dy=t[1]-s[1],r=Math.hypot(dx,dy)||1;
     const u=dy/r,v=-dx/r,dir=i?-1:1;
     const tip=[mid[0]+u*dir*24,mid[1]+v*dir*24];
     line(mid,tip,c,1.2);tag(tip,String(i+1),c);return
   }
   if(focus){
     tag(a,edge.aName,c,'#fff',a[1]<=b[1]?-18:18);
     tag(b,edge.bName,c,'#fff',a[1]<=b[1]?18:-18)
   }else tag(mid,A(edge.d),c,'#fff',-22)
 });
 const l=[50,20,10,5,2,1].find(n=>n*scale<Math.min(90,w*.22))||1;
 line([15,h-13],[15+l*scale,h-13],'#526880',1.5);
 for(const x of [15,15+l*scale])line([x,h-16],[x,h-10],'#526880',1.6);
 ctx.textAlign='left';ctx.fillStyle='#3a5368';ctx.font='12px -apple-system,sans-serif';ctx.fillText(l+' Å',15,h-21);
}
function average(points){return [0,1,2].map(d=>points.reduce((s,p)=>s+p[d],0)/points.length)}
function spanOf(points,c){return points.reduce((v,p)=>Math.max(v,Math.hypot(p[0]-c[0],p[1]-c[1],p[2]-c[2])),0)}
function redraw(){for(const v of views)drawScene(v)}
function spin(el){
 let p=null;
 el.onpointerdown=e=>{if(!e.isPrimary)return;el.setPointerCapture(e.pointerId);p=[e.clientX,e.clientY];el.style.cursor='grabbing'};
 el.onpointermove=e=>{if(!p||!e.isPrimary)return;az-=(e.clientX-p[0])*.012;tilt-=(e.clientY-p[1])*.012;p=[e.clientX,e.clientY];redraw()};
 el.onlostpointercapture=el.onpointercancel=el.onpointerup=()=>{p=null;el.style.cursor='grab'};
 el.onkeydown=e=>{const d={ArrowRight:[-.16,0],ArrowLeft:[.16,0],ArrowUp:[0,.16],ArrowDown:[0,-.16]}[e.key];if(!d)return;e.preventDefault();az+=d[0];tilt+=d[1];redraw()};
}
