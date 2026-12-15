// Inside refresh(). The review and --check keep the requested allowance. Any preview is local.
{
 const lim=data.limits.fixed_C1;
 let panel=$('repair');
 if(!panel){
  panel=make('section');panel.id='repair';$('insight').after(panel);
  const line=make('div',null,'line'),controls=make('div',null,'actions');
  const title=make('h2','Fixed C1′ · Can the backbone reach?');
  const radius=make('input');radius.id='allowance';radius.type='number';radius.min='0';radius.step='any';
  radius.value=lim.radius_A;radius.setAttribute('aria-label','Preview per-atom movement in angstroms');
  radius.style.cssText='width:6em;padding:6px;border:1px solid #89a9b4;border-radius:6px;font:inherit';
  const saved=btn('Reset to '+lim.radius_A+' Å',()=>{radius.value=lim.radius_A;draw()});
  controls.append(radius,make('span','Å per atom'),saved);line.append(title,controls);
  const explanation=make('p','Bars show the minimum movement of at least one atom. The tick marks the allowance from each model. A preview leaves the saved result unchanged.','note');
  const rows=make('div',null,duo?'twins':'twins single');rows.id='estimates';rows.setAttribute('aria-live','polite');
  const proof=make('details'),upper=n=>A(Math.ceil(n*1e5)/1e5,5);
  proof.append(make('summary','Which atoms have to move?'),
   make('p','Hold the C1′ atom on each side. If their separation exceeds '+upper(lim.C1_C1_max_A)+', the tested DNA intervals require one of them to move. Otherwise, the bars give a minimum movement for at least one atom. A shorter bar cannot establish that a repair will work.'),
   make('p','With a new phosphate, P and its nonbridging oxygens may move freely. O3′, O5′ and both sugars still have to reach. We check O3′–O5′, C3′–C5′ and donor C1′–acceptor O5′. Keeping P adds the O3′–P and donor C1′–P bounds.'),
   make('p','Split the C2′–C3′ bond at two thirds from C2′. From C1′ to that point, then to O3′, then through P to O5′, the three chord limits are '+lim.C1_O5_chords_A.map(upper).join(', ')+'. Their sum bounds the span at '+upper(lim.C1_O5_max_A)+'. This uses eight DNA intervals, including four sugar terms beyond the 14 displayed for each link.'),
   make('p','Each chord uses the upper bond lengths and included angle. The JSON records these conditional limits. Differences up to '+A(lim.guard_A,4)+' are treated as unresolved. A preview never changes a model, its review or the saved measurements.'));
  panel.append(line,explanation,rows,proof);radius.oninput=draw;
  if(query.get('reach')==='1')requestAnimationFrame(()=>panel.scrollIntoView({block:'center'}))
 }
 function draw(){
  const rows=$('estimates'),r=$('allowance').valueAsNumber;
  rows.replaceChildren();
  if(!Number.isFinite(r)||r<0){rows.append(make('p','Enter a finite, nonnegative allowance.'));return}
  const links=v=>v.show.filter(e=>e.step&&!e.nick), guard=lim.guard_A;
  const max=Math.max(1,r,...views.flatMap(v=>links(v).map(e=>e.step.fixed_C1).filter(h=>!h.fixed_span_excluded).map(h=>h.retained_P_floor_A)));
  const floor=n=>A(Math.max(0,Math.floor(n*1000))/1000,3);
  for(const v of views){
   const box=make('div');box.append(make('h3',v.label+' · '+v.sel.name));box.style.marginTop='14px';rows.append(box);
   for(const {step:s} of links(v)){
    const h=s.fixed_C1,i=step(s),j=site(s.strand,s.after+1),head=make('div',null,'line');
    head.style.marginTop='13px';head.append(make('strong',i+' → '+j),make('small','C1′–O5′ '+A(h.C1_O5_A,4)));box.append(head);
    if(h.fixed_span_excluded){
     const word=make('p','C1′–C1′ spans '+A(h.C1_C1_A,4)+'. At least one C1′ must move to reach ≤ '+A(Math.ceil(lim.C1_C1_max_A*1e4)/1e4,4)+'.','note');
     word.style.color='var(--warn)';box.append(word);continue
    }
    for(const [name,d] of [['P limited',h.retained_P_floor_A],['P free',h.new_P_floor_A]]){
     const over=d>r+guard,color=over?'var(--warn)':'#526a82';
     const bar=make('div'),fill=make('div'),tick=make('div'),line=make('div',null,'line');
     bar.style.cssText='margin:4px 2px 10px 0;height:8px;background:#eaf0f3;border-radius:6px;position:relative';
     fill.style.cssText='height:100%;border-radius:6px;background:'+color+';width:'+(d/max*100)+'%';
     tick.style.cssText='position:absolute;top:-3px;height:14px;border-left:2px solid var(--ink);left:'+(r/max*100)+'%';
     const state=make('strong',over?'Excluded':'Unresolved');state.style.color=color;
     line.append(make('span',name+' ≥ '+floor(d)),state);bar.append(fill,tick);box.append(line,bar)
    }
    box.append(make('small',h.O5_floor_A>=.001?'O5′ at '+j+' needs ≥ '+floor(h.O5_floor_A)+' to come within '+A(Math.ceil(lim.C1_O5_max_A*1e5)/1e5,5)+' of '+i+' C1′.':'The C1′–O5′ span alone gives no movement limit to 0.001 Å.'))
   }
  }
 }
 panel.hidden=!['joins','steps'].includes(mode)||!views[0].show.some(e=>!e.nick);
 if(!panel.hidden)draw()
}
