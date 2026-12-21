// Offline overview. Geometry, site order and selections come from the measured report.
const overview=(()=>{
 const clouds=__OVERVIEW__;
 const wrap=el('overview'),cw=el('whole'),ctx=cw.getContext('2d');
 if(!clouds){
   wrap.hidden=true;el('localAtoms').hidden=true;el('overviewLimit').hidden=false;
   return {archive(){},sync(){}};
 }
 const plus=(x,y)=>x.map((a,i)=>a+y[i]),mult=(x,w)=>x.map(a=>a*w);
 const sub=(x,y)=>plus(x,mult(y,-1)),dot=(x,y)=>x.reduce((z,k,i)=>z+k*y[i],0);
 const len=x=>Math.sqrt(dot(x,x)),unit=x=>mult(x,1/(len(x)||1));
 const cross=(a,b)=>a.map((x,i)=>a[(i+1)%3]*b[(i+2)%3]-a[(i+2)%3]*b[(i+1)%3]);
 function orient(x,y){
   const i=unit(x),k=unit(cross(i,y));return [i,cross(k,i),k]
 }
 const colors=['#ffc463','#48e2c8','#ff886c','#ba9dff','#f88db1','#66c1ff','#d0ed74'];
 const keys=[...new Set(rows.map(r=>r.site.split(':')[0]))],ink=new Map();
 for(const [j,key] of keys.entries()){
   const color=colors[j%colors.length];ink.set(key,color);
   if(keys.length<=10){
     const chip=document.createElement('span');chip.style.color=color;
     chip.append(document.createElement('i'),key);el('palette').append(chip)
   }
 }
 if(keys.length>10)el('palette').textContent=keys.length+' chains';
 const line=[],particles=[],sites=[],points=[],sugars=new Map();
 for(const r of doc.nucleotides?.copies||[]){
   if(r.asu){const atom=r.atoms.find(a=>a[0]==="C1'");if(atom)sugars.set(r.site,atom[2])}
 }
 function link(p,q,c,t,m=0){if(p&&q)line.push([p,q,c,t,m])}
 for(const [k,r] of rows.entries()){
   const s=r.site,c=ink.get(s.split(':')[0]),b=r.backbone;
   particles.push([r.xyz,c,k]);points.push(r.xyz);
   // Only measured intra-strand connections. Never bridge a missing phosphate.
   if(r.connected&&k)link(rows[k-1].backbone[5],r.xyz,c,2.5);
   link(b[0],b[3],c,2.5);link(b[3],b[5],c,2.5);link(b[3],sugars.get(s),c,1.5);
 }
 const c1=s=>sugars.get(s);
 for(const t of doc.paired||[]){
   for(const [j,u] of t.axis.entries()){
     const v=t.partner[j];
     if(!c1(u)||!c1(v))continue;
     if(j>=t.tips){link(c1(u),c1(v),'#a0becc',1.25,1);continue}
     if(!Array.isArray(t.partner_shift))continue;
     for(const [own,mate,offset] of [[u,v,t.partner_shift],[v,u,mult(t.partner_shift,-1)]]){
       const r=rows[byName.get(mate)];if(!r)continue;
       const h=plus(c1(mate),offset),q=plus(r.xyz,offset),b=r.backbone[3];
       link(c1(own),h,'#d8baff',1.3,2);
       if(b){const w=plus(b,offset);link(h,w,'#d8baff',2,2);link(w,q,'#d8baff',2,2)}
       particles.push([q,'#d8baff',-1])
     }
   }
 }
 el('mates').hidden=!particles.some(p=>p[2]===-1);
 el('unitLabel').textContent='1× = '+clouds.unit.toFixed(2)+' Å';
 el('spacingLabel').textContent=Math.max(...clouds.basis.map(len)).toFixed(2)+' Å';
 const tracks=(doc.paired||[]).map(t=>t.axis.map(s=>rows[byName.get(s)]?.xyz).filter(Boolean))
   .filter(a=>a.length>=2).map(a=>sub(a.at(-1),a[0])).filter(a=>len(a)>.01);
 let rot,centre,scale,z=1,turn,prev='',picked=-1,lastW,lastH,tick,framing;
 const cardinal=[[1,0,0],[0,1,0],[0,0,1]];
 function longest(v){return v.reduce((x,y)=>len(x)>len(y)?x:y,[0,0,0])}
 const first=tracks[0]||longest(points.map(p=>sub(p,clouds.cen)));
 const x=len(first)>.01?first:cardinal[0];
 const y=[...tracks.slice(1),...cardinal].find(p=>len(cross(unit(x),unit(p)))>.12);
 const ref=orient(x,y);
 function home(arms=false){
   rot=arms?orient(plus(ref[1],mult(ref[2],.18)),sub(ref[0],mult(ref[2],.36))):orient(plus(ref[0],mult(ref[2],.57)),sub(ref[1],mult(ref[2],.19)));
   z=1;framing=rot;scale=0;el('arms').setAttribute('aria-pressed',arms);
   centre=rot.map(ax=>{const r=points.map(e=>dot(e,ax));return mult(ax,(Math.min(...r)+Math.max(...r))/2)}).reduce(plus)
 }
 home(params.get('arms')==='1');
 const saved=(params.get('view')||'').split(',').map(Number);
 if(saved.length===7&&saved.every(Number.isFinite)&&saved[6]>=.30&&saved[6]<=5&&Math.abs(len(saved.slice(0,3))-1)<.01&&Math.abs(len(saved.slice(3,6))-1)<.01&&Math.abs(dot(saved.slice(0,3),saved.slice(3,6)))<.01){rot=orient(saved.slice(0,3),saved.slice(3,6));z=saved[6]}
 const ids=['main','loss','gain','mainLevel','diffLevel','contrast'];
 for(const id of ids){
   const a=el('t'+id),b=el(id);
   if(b.tagName==='SELECT')a.innerHTML=b.innerHTML;
   a[id==='contrast'?'oninput':'onchange']=()=>{
     if(a.type==='checkbox')b.checked=a.checked;else b.value=a.value;
     b.dispatchEvent(new Event(id==='contrast'?'input':'change',{bubbles:true}));
   };
 }
 for(const id of ['mapMode','mates']){
   const btn=el(id);
   if(params.has(id))btn.setAttribute('aria-pressed',params.get(id)==='1');
   btn.onclick=()=>{btn.setAttribute('aria-pressed',!on(id));render()};
 }
 function archive(q){
   for(const id of inputs)q.set(id,el(id).value);q.set('around',on('atSite')?'site':'model');
   q.set('arms',+on('arms'));
   q.set('view',rot.slice(0,2).flat().concat(z).map(t=>t.toFixed(5)).join(','));
   for(const id of ['mapMode','mates'])q.set(id,+on(id))
 }
// Cache one true periodic cell at the requested level, independent of the viewing angles.
 const lim=(x,l,h)=>Math.max(l,Math.min(h,x));
 const inputs=['offFade','atomLight','mapRange','mateRange'];
 const decode=s=>Uint8Array.from(atob(s),x=>x.charCodeAt(0));
 const surfaceCache={},layersReady=new Map(),mapGrid=[],spacing=clouds.unit;
 const distanceGrid=decode(clouds.dist);
 const dshape=clouds.shape,corner=clouds.lo,step=clouds.pitch;
 function clearance(x,y,z){
   x=(x-corner[0])/step;y=(y-corner[1])/step;z=(z-corner[2])/step;
   if(x<0||x>=dshape[0]-1||y<0||y>=dshape[1]-1||z<0||z>=dshape[2]-1)return 32;
   const ix=x|0,iy=y|0,iz=z|0,X=x-ix,Y=y-iy,Z=z-iz,s=dshape[2],t=dshape[1]*s,m=ix*t+iy*s+iz,g=distanceGrid;
   const a=((1-Z)*g[m]+Z*g[m+1])*(1-Y)+((1-Z)*g[m+s]+Z*g[m+s+1])*Y;
   const b=((1-Z)*g[m+t]+Z*g[m+t+1])*(1-Y)+((1-Z)*g[m+s+t]+Z*g[m+s+t+1])*Y;
   return Math.round(((1-X)*a+X*b)/8)
 }
 const vec=clouds.basis.map((q,j)=>mult(q,clouds.dims[j]));
 const edges=vec.map((v,j)=>{const normal=unit(cross(vec[(j+1)%3],vec[(j+2)%3]));return Math.abs(dot(v,normal))});
 const corners=[];
 for(const a of [-.5,.5])for(const b of [-.5,.5])for(const c of [-.5,.5])corners.push(plus(plus(mult(vec[0],a),mult(vec[1],b)),mult(vec[2],c)));
 const span=Math.max(...corners.map(len))+1.5;
 // Sphere in Cartesian space, conservatively bounded by the reciprocal basis.
 const fractional=p=>clouds.inverse.map(r=>dot(r,p));
 function translation(a,b,c){return plus(plus(mult(vec[0],a),mult(vec[1],b)),mult(vec[2],c))}
 function eachShift(delta,radius,pad,visit){
   const f=fractional(delta),extent=edges.map(t=>radius/t+pad+1e-8);
   const low=f.map((x,j)=>Math.ceil(x-extent[j])),high=f.map((x,j)=>Math.floor(x+extent[j]));
   for(let a=low[0];a<=high[0];a++)for(let b=low[1];b<=high[1];b++)for(let c=low[2];c<=high[2];c++){
     visit(a,b,c,translation(a,b,c))
   }
 }
 let lastImages;
 function images(centre){
   if(lastImages?.centre===centre)return lastImages.all;
   const all=[];
   // Each map tile extends half a fractional cell along each lattice vector.
   eachShift(sub(centre,clouds.cen),2*spacing,.5,(a,b,c,p)=>all.push([[a,b,c],p]));
   lastImages={centre,all};return all
 }
 function cellCloud(layer,level){
   if(surfaceCache[layer]?.level===level)return surfaceCache[layer].points;
   const g=layer==='main'?0:1;
   if(!mapGrid[g]){
     let bytes=decode(clouds.maps[g]);
     if(new Uint8Array(new Int16Array([1]).buffer)[0]!==1)for(let j=0;j<bytes.length;j+=2){const t=bytes[j];bytes[j]=bytes[j+1];bytes[j+1]=t}
     mapGrid[g]=new Int16Array(bytes.buffer)
   }
   const v=mapGrid[g],t=Math.round(level/clouds.quantum)*(layer==='loss'?-1:1);
   const [nx,ny,nz]=clouds.dims,N=ny*nz,[a,b,c]=clouds.basis,o=clouds.origin;
   let raw=new Float32Array(192000),n=0;
   function edge(p,q,x,y,z,ax){
     if((p<t)===(q<t))return;
     const r=(t-p)/(q-p);
     if(n+3>raw.length){const more=new Float32Array(raw.length*2);more.set(raw);raw=more}
     raw[n++]=x+r*ax[0];raw[n++]=y+r*ax[1];raw[n++]=z+r*ax[2];
   }
   for(let x=0;x<nx;x++)for(let y=0;y<ny;y++){
     const h=x*N+y*nz,dx=x+1===nx?N*(1-nx):N,dy=y+1===ny?nz*(1-ny):nz;
     const q=o[0]+x*a[0]+y*b[0],r=o[1]+x*a[1]+y*b[1],s=o[2]+x*a[2]+y*b[2];
     for(let z=0;z<nz;z++){
       const j=h+z,p=v[j],X=q+z*c[0],Y=r+z*c[1],Z=s+z*c[2];
       edge(p,v[j+dx],X,Y,Z,a);edge(p,v[j+dy],X,Y,Z,b);edge(p,v[z+1===nz?h:j+1],X,Y,Z,c)
     }
   }
   const points=raw.subarray(0,n);surfaceCache[layer]={level,points};return points
 }
 function shell(layer,level,focus,radius){
   const old=layersReady.get(layer);
   if(old&&old.focus===focus&&old.level===level&&old.radius===radius)return old;
   const grid=cellCloud(layer,level),bins=Array.from({length:33},()=>[]),R=radius*radius;
   let n=0;
   for(const [,d] of images(focus)){
     if(len(sub(plus(clouds.cen,d),focus))>radius+span)continue;
     const dx=d[0],dy=d[1],dz=d[2];
     for(let k=0;k<grid.length;k+=3){
       const x=grid[k]+dx,y=grid[k+1]+dy,z=grid[k+2]+dz;
       if((x-focus[0])**2+(y-focus[1])**2+(z-focus[2])**2>R)continue;
       // Refuse the whole layer instead of retaining a partial map in dense cells.
       if(n===2000000){
         const result={focus,radius,level,limited:true};
         layersReady.set(layer,result);return result
       }
       const slot=clearance(x,y,z);
       bins[slot].push(x,y,z);n++
     }
   }
   const result={focus,radius,level,bins:bins.map(b=>Float32Array.from(b)),n};
   layersReady.set(layer,result);return result
 }
 const slider=x=>Number(el(x).value);
 const multiplier=v=>v===0?'Off':v+'×';
 function refresh(id){
   const s=el(id),v=+s.value,m=id.endsWith('Range'),out=s.parentElement.querySelector('output');
   out.textContent=m?multiplier(v):v+'%';
   s.style.setProperty('--pos',(v-s.min)*100/(s.max-s.min)+'%');
   const desc=out.textContent+(m&&v>0?' · '+(v*spacing).toFixed(1)+' Å':'');
   s.setAttribute('aria-valuetext',desc);s.title=desc;
 }
 function centreMode(site){
   el('atSite').setAttribute('aria-pressed',!!site);el('atModel').setAttribute('aria-pressed',!site);
 }
 centreMode(params.get('around')==='site');
 el('atSite').onclick=()=>{centreMode(true);queue()};
 el('atModel').onclick=()=>{centreMode(false);queue()};
 for(const id of inputs){
   const s=el(id),raw=params.get(id);
   if(raw!==null&&raw!==''&&Number.isFinite(+raw))s.value=raw;
   refresh(id);s.oninput=()=>{refresh(id);queue();if(id==='atomLight'){el('smallAtoms').value=s.value;draw()}};
 }
 el('smallAtoms').value=el('atomLight').value;
 el('smallAtoms').oninput=()=>{el('atomLight').value=el('smallAtoms').value;el('atomLight').oninput()};
 const focal=()=>on('atSite')?rows[i].xyz:clouds.cen;
 const film=document.createElement('canvas'),filmCtx=film.getContext('2d',{willReadFrequently:true});
 let filmKey='',basePixels=null;
 function paintCloud(focus,X,Y,u,v,coverage,pt,w,h){
   const fade=slider('offFade')*.01,rad=slider('mapRange')*spacing;
   const notice=el('contourLimit');
   if(!on('mapMode')){notice.hidden=true;cw.dataset.shown='0';cw.dataset.cloud='0';filmKey='';return}
   const width=Math.round(w),height=Math.round(h);
   const key=[...focus,X,Y,...u,...v,coverage,pt,w,h,fade,rad,el('mainLevel').value,el('diffLevel').value,...['main','gain','loss'].map(l=>el(l).checked)].join('/');
   if(key===filmKey){ctx.drawImage(film,0,0,w,h);return}
   if(!basePixels||width!==film.width||height!==film.height){
     film.width=width;film.height=height;
     const bg=filmCtx.createRadialGradient(w*.5,h*.45,0,w*.5,h*.54,Math.max(w*.62,h*.86));
     bg.addColorStop(0,'#19384b');bg.addColorStop(.62,'#0c2336');bg.addColorStop(1,'#061724');
     filmCtx.fillStyle=bg;filmCtx.fillRect(0,0,width,height);
     basePixels=filmCtx.getImageData(0,0,width,height);
   }
   const frame=filmCtx.createImageData(width,height),px=frame.data;px.set(basePixels.data);
   let n=0,painted=0;
   const omitted=[];
   for(const [layer,red,green,blue] of [['main',117,175,255],['gain',55,247,163],['loss',255,82,107]]){
     if(!on('mapMode')||!el(layer).checked)continue;
     const cls=shell(layer,+el(layer==='main'?'mainLevel':'diffLevel').value,focus,rad);
     if(cls.limited){
       omitted.push({main:'main',gain:'positive',loss:'negative'}[layer]);
       cw.dataset[layer+'Count']='limited';continue
     }
     cw.dataset[layer+'Count']=String(cls.n);n+=cls.n;
     const sz=layer==='main'?pt:pt*1.12;
     for(let g=32;g>=0;g--){
       const data=cls.bins[g];
       if(!data.length)continue;
       const q=lim((g*.5-2)/(14-11*fade),0,1),tail=(1-fade)**4;
       const weight=1-(1-tail)*q*q*(3-2*q);
       const alpha=(layer==='main'?.26:.53)*coverage*weight;
       if(alpha<.00195)continue;
       for(let k=0;k<data.length;k+=3){
         const x=data[k],y=data[k+1],t=data[k+2];
         const ax=X+x*u[0]+y*u[1]+t*u[2],ay=Y+x*v[0]+y*v[1]+t*v[2];
         if(ax<0||ax>w||ay<0||ay>h)continue;
         // Paint a subpixel square straight into the retained map layer. No dot decimation.
         const x0=Math.max(0,ax-sz*.5),x1=Math.min(width,ax+sz*.5);
         const y0=Math.max(0,ay-sz*.5),y1=Math.min(height,ay+sz*.5);
         for(let r=y0|0;r<y1;r++){
           const alf=alpha*(Math.min(y1,r+1)-Math.max(y0,r));
           let n0=(width*r+(x0|0))*4;
           for(let c=x0|0;c<x1;c++,n0+=4){
             const opacity=alf*(Math.min(x1,c+1)-Math.max(x0,c));
             px[n0]+=(red-px[n0])*opacity;
             px[n0+1]+=(green-px[n0+1])*opacity;
             px[n0+2]+=(blue-px[n0+2])*opacity
           }
         }
         painted++
       }
     }
   }
   notice.hidden=!omitted.length;
   if(omitted.length)notice.textContent='Too many dots to show the '+omitted.join(' and ')+' contour. Reduce the density radius or raise the level.';
   filmCtx.putImageData(frame,0,0);filmKey=key;ctx.drawImage(film,0,0,w,h);
   ctx.globalAlpha=1;cw.dataset.cloud=String(n);cw.dataset.shown=String(painted)
 }
 let nearby;
 function neighbours(focus,radius){
   if(nearby&&nearby.focus===focus&&nearby.radius===radius)return nearby;
   const groups=new Map(),seen=rows.map(r=>[r.xyz]);
   let count=0;
   if(radius>0)for(const op of clouds.operations){
     const apply=p=>plus(op.rotation.map(r=>dot(r,p)),op.offset);
     for(const [k,row] of rows.entries()){
       const p=apply(row.xyz);
       eachShift(sub(focus,p),radius,0,(a,b,c,d)=>{
         const point=plus(p,d);
         // Lattice translations can land exactly on an integral multiple of one edge.
         if(len(sub(point,focus))>radius+1e-7||seen[k].some(q=>len(sub(q,point))<1e-5))return;
         seen[k].push(point);
         const key=op.operator+' + ('+[a,b,c].join(', ')+')';
         if(!groups.has(key))groups.set(key,[]);
         const path=row.backbone.map(q=>q?plus(apply(q),d):null);
         groups.get(key).push({k,path});count++
       })
     }
   }
   const table=el('wholeImages');
   table.textContent=count?[...groups].map(([key,items])=>key+' · '+items.length+' P').join('\n'):
     (radius?'No other phosphate in range.':'Symmetry off.');
   nearby={focus,radius,groups,count};return nearby
 }
 function companions(focus,X,Y,u,v,light,size){
   const rad=slider('mateRange')*spacing;
   const {groups,count}=neighbours(focus,rad);
   if(light&&count){
     ctx.save();ctx.lineCap='round';ctx.lineWidth=1.65*size;ctx.strokeStyle='#c8adff';ctx.fillStyle='#e6d6ff';
     const project=p=>[X+dot(u,p),Y+dot(v,p)],beads=[];
     function trace(a,b){if(a&&b){ctx.moveTo(...project(a));ctx.lineTo(...project(b))}}
     ctx.beginPath();
     for(const group of groups.values()){
       let prev;
       for(const item of group){
         const {k,path}=item;
         if(rows[k].connected&&prev?.k===k-1)trace(prev.path[5],path[0]);
         trace(path[0],path[3]);trace(path[3],path[5]);beads.push(project(path[0]));prev=item
       }
     }
     ctx.globalAlpha=.33*light;ctx.stroke();ctx.globalAlpha=.55*light;ctx.beginPath();
     for(const [x,y] of beads){ctx.moveTo(x+1.7*size,y);ctx.arc(x,y,1.7*size,0,2*Math.PI)}
     ctx.fill();ctx.restore()
   }
   cw.dataset.external=String(count);cw.dataset.images=String(groups.size);
   el('atSite').textContent=rows[i].site;
   el('fieldStats').textContent=(on('mapMode')?'Map '+(spacing*slider('mapRange')).toFixed(1)+' Å':'Map off')
     +(rad?' · '+count.toLocaleString('en')+' P in '+groups.size+' images':'')
 }
 function bead(x,y,size,c,stroke){
   ctx.beginPath();ctx.arc(x,y,size,0,Math.PI*2);
   if(c){ctx.fillStyle=c;ctx.fill()}
   if(stroke){ctx.lineWidth=1.1;ctx.strokeStyle=stroke;ctx.stroke()}
 }
 function measure(k){
   const r=rows[k];el('hot').textContent=r.site+'  '+r.base+'  ·  '+fmt(r.main)+'σ main  ·  '+fmt(r.diff)+'σ diff';
 }
 function render(){
   const w=cw.clientWidth,h=cw.clientHeight;if(!w||!h)return;
   lastW=w;lastH=h;
   const d=Math.min(devicePixelRatio||1,2);
   if(cw.width!==Math.round(w*d)||cw.height!==Math.round(h*d)){cw.width=Math.round(w*d);cw.height=Math.round(h*d)}
   ctx.setTransform(d,0,0,d,0,0);
   const bg=ctx.createRadialGradient(w*.5,h*.45,0,w*.5,h*.54,Math.max(w*.62,h*.86));
   bg.addColorStop(0,'#19384b');bg.addColorStop(.62,'#0c2336');bg.addColorStop(1,'#061724');
   ctx.fillStyle=bg;ctx.fillRect(0,0,w,h);
   if(!scale||picked!==lastH*10000+lastW){
     const init=framing;
     const width=axis=>2*Math.max(...points.map(p=>Math.abs(dot(sub(p,centre),axis))))+20;
     scale=Math.min((w-32)/width(init[0]),(h-56)/width(init[1]));picked=lastH*10000+lastW;
   }
   const follow=lim((z-1)/1.1,0,1),target=on("atSite")?rows[i].xyz:plus(centre,mult(sub(rows[i].xyz,centre),follow));
   const f=z*scale,u=mult(rot[0],f),v=mult(rot[1],-f),X=w/2-dot(u,target),Y=h/2-dot(v,target);
   const project=p=>[dot(u,p)+X,dot(v,p)+Y,dot(rot[2],sub(p,centre))];
   const coverage=+el('contrast').value*.01,pt=lim(Math.max(...clouds.basis.map(len))*f*.52,1,3.6);
   const focus=focal(),light=slider('atomLight')*.01;
   const objects=[],mates=on('mates'),size=lim(f*.83,.65,2);
   paintCloud(focus,X,Y,u,v,coverage,pt,w,h);
   companions(focus,X,Y,u,v,light,size);
   for(const [p,q,c,thick,kind]of line){
     if(kind===2&&!mates)continue;
     const a=project(p),b=project(q);objects.push([(a[2]+b[2])/2,a,b,c,thick,kind])
   }
   sites.length=0;
   for(const [p,c,k]of particles){
     if(k<0&&!mates)continue;
     const a=project(p);objects.push([a[2]+.6,a,null,c,0,k]);if(k>=0)sites.push([...a,k]);
   }
   objects.sort((a,b)=>a[0]-b[0]);ctx.lineCap='round';
   for(const [depth,a,b,c,t,m]of objects){
     const front=light*lim(.87+depth/210,.45,1);
     if(!b){
       ctx.globalAlpha=front;bead(a[0],a[1],2.45*size,c,'#071d2d');
       if(f>2.25)bead(a[0]-.52*size,a[1]-.52*size,.75*size,'#ffffffab');
     }else{
       ctx.beginPath();ctx.moveTo(a[0],a[1]);ctx.lineTo(b[0],b[1]);
       ctx.lineWidth=t*size;ctx.strokeStyle=c;ctx.globalAlpha=front*(m===1?.68:.98);ctx.stroke()
     }
   }
   ctx.globalAlpha=1;
   const [px,py]=project(rows[i].xyz);
   const nm=rows[i].site;
   ctx.font='750 13px system-ui';
   const half=Math.min(w/3,Math.max(22,ctx.measureText(nm).width/2+8));
   const tx=lim(px+(px>w*.55?-1:1)*(half+26),half+5,w-half-5),ty=lim(py+(py<h*.38?32:-34),47,h-48);
   labelBoxes.set(cw,[]);
   if(showLabels&&px>=0&&px<w&&py>=0&&py<h){
     labelBoxes.get(cw).push([tx,ty,half,11]);
     bead(px,py,13,'#ffd47625','#ffe093');bead(px,py,5.2,'#ffe38c','#101d29');
     ctx.lineWidth=1.3;ctx.strokeStyle='#ffe4a5';
     ctx.beginPath();ctx.moveTo(px,py);ctx.lineTo(tx,ty);ctx.stroke();
     ctx.fillStyle='#ffe49a';ctx.beginPath();ctx.roundRect(tx-half,ty-11,half*2,22,5);ctx.fill();
     ctx.fillStyle='#102636';ctx.font='750 13px system-ui';ctx.textAlign='center';ctx.fillText(nm,tx,ty+4,2*half-8)
   }
   ctx.font='600 11px system-ui';ctx.textAlign='right';ctx.fillStyle='#bcdae6';
   const A=f>5?10:20;
   ctx.fillText(A+' Å',w-15,h-24);ctx.fillRect(w-15-A*f,h-18,A*f,1.5);
   cw.dataset.site=rows[i].site;cw.dataset.visible=String(sites.length);measure(i)
 }
 function queue(){if(!tick)tick=requestAnimationFrame(()=>{tick=null;render()})}
 function hit(e){
   let rect=cw.getBoundingClientRect(),min=13,k=-1;
   for(const [x,y,depth,ix] of sites){
     let d=Math.hypot(e.clientX-rect.left-x,e.clientY-rect.top-y);
     if(d<min){min=d;k=ix}
   }
   return k
 }
 function adjust(u0,v0,dx,dy){
   const n=cross(u0,v0),rx=plus(mult(u0,Math.cos(dx)),mult(n,Math.sin(dx)));
   return orient(rx,plus(mult(v0,Math.cos(dy)),mult(cross(rx,v0),Math.sin(dy))));
 }
 function zoomAll(q){z=lim(z*q,.30,5);queue()}
 cw.onpointerdown=e=>{cw.setPointerCapture(e.pointerId);turn=[e.clientX,e.clientY,rot,false];cw.style.cursor='grabbing'};
 cw.onpointermove=e=>{
   if(turn){
     const dx=e.clientX-turn[0],dy=e.clientY-turn[1];
     if(Math.hypot(dx,dy)>3)turn[3]=true;
     if(turn[3]){rot=adjust(...turn[2].slice(0,2),dx*.009,-dy*.009);queue()}
   }else{const k=hitLabel(cw,e)?i:hit(e);measure(k<0?i:k);cw.style.cursor=k<0?'grab':'pointer'}
 };
 cw.onpointerup=e=>{
   if(turn&&!turn[3]&&Math.hypot(e.clientX-turn[0],e.clientY-turn[1])<=3){
     const k=hitLabel(cw,e)?i:hit(e);
     if(k===i)toggleLabels();else if(k>=0)jump(k)
   }
   turn=null;cw.style.cursor='grab';measure(i)
 };
 cw.onpointerleave=()=>measure(i);
 cw.onpointercancel=()=>{turn=null;measure(i)};
 cw.onwheel=e=>{e.preventDefault();zoomAll(Math.exp(-.001*e.deltaY))};
 cw.onkeydown=e=>{if(e.key.startsWith('Arrow')){e.preventDefault();rot=adjust(rot[0],rot[1],e.key==='ArrowRight'?.15:e.key==='ArrowLeft'?-.15:0,e.key==='ArrowUp'?.15:e.key==='ArrowDown'?-.15:0);queue()}};
 el('closer').onclick=()=>zoomAll(1.23);el('farther').onclick=()=>zoomAll(1/1.23);
 el('homeAll').onclick=()=>{home();centreMode(false);queue()};
 el('arms').onclick=()=>{home(!on('arms'));queue()};
 el('goLocal').onclick=()=>el('local').scrollIntoView();
 el('opposite').onclick=()=>{rot=[mult(rot[0],-1),rot[1],mult(rot[2],-1)];queue()};
 el('bigAll').onclick=()=>{const val=el('overview').classList.toggle('large');el('bigAll').setAttribute('aria-pressed',val);el('bigAll').textContent=val?'Compact':'Expand';queue();el('overview').scrollIntoView({block:'start'})};
 return {archive,sync(){

   for(const id of ids){
     const a=el('t'+id),b=el(id);if(a.type==='checkbox')a.checked=b.checked;else a.value=b.value
   }
   const s=[i,showLabels,...ids.map(id=>el(id).type==='checkbox'?el(id).checked:el(id).value),cw.clientWidth,cw.clientHeight].join('/');
   if(s!==prev){prev=s;render()}
 }};
})();
