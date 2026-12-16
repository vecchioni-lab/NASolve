// A local preview of the gap limit. Keep the measured backbone and contact flags unchanged.
{
 const policy=data.limits.stitch;
 let panel=$('stitch');
 if(!panel){
  panel=make('section');panel.id='stitch';$('insight').after(panel);
  const line=make('div',null,'line'),controls=make('label',null,'actions');
  const limit=make('input');limit.id='stitchMax';limit.type='number';limit.step='any';
  limit.value=policy.maximum_A;limit.style.cssText='width:6em;padding:6px;border:1px solid #89a9b4;border-radius:6px;font:inherit';
  controls.append(make('strong','Max gap'),limit,make('span','Å'));
  const bar=make('div',null,'actions');
  bar.append(controls,btn('Reset to '+policy.maximum_A+' Å',()=>{limit.value=policy.maximum_A;drawStarts()}));
  line.append(make('h2','Which gaps could we try stitching?'),bar);
  const results=make('div',null,duo?'twins':'twins single');results.id='stitchResult';
  results.setAttribute('aria-live','polite');results.style.margin='14px 0';
  panel.append(line,make('p','Starting O3′–P distances only. Routine through '+policy.routine_through_A+
    ' Å, then caution up to the limit. Select a gap to see both atoms. The true opening is excluded.','note'),
    results,make('p','Before AutoRefine, reopen the repaired file with ordinary Phenix recognition ('+
      policy.ordinary_recognition_A+' Å). Verify the intended bonds, angles and torsions. Reject clashes or invalid chemistry. Previewing a limit leaves the model and saved report unchanged.','note'));
  limit.oninput=drawStarts;
  if(query.get('stitch')==='1')requestAnimationFrame(()=>panel.scrollIntoView({block:'center'}))
 }
 function drawStarts(){
  const out=$('stitchResult'),cut=$('stitchMax').valueAsNumber;
  out.replaceChildren();
  if(!Number.isFinite(cut)||cut<=0){out.append(make('p','Enter a positive finite gap in Å.'));return}
  for(const v of views){
   const m=v.sel,box=make('div'),buttons=make('div',null,'actions');
   const counts={Routine:0,Caution:0,Outside:0};
   buttons.style.marginTop='9px';
   m.steps.forEach((s,i)=>{
    const state=s.distance_A>cut?'Outside':s.distance_A>policy.routine_through_A?'Caution':'Routine';
    counts[state]++;
    if(s.in_range&&state!=='Outside')return;
    const name=step(s)+' → '+site(s.strand,s.after+1),label=s.distance_A<data.limits.O3_P_range_A[0]?'Compressed':state;
    const b=btn(name+' · '+A(s.distance_A,3),()=>{
     slot=v.id;inspectStep(i);$('cards').scrollIntoView({block:'center'})
    },mode==='steps'&&i===selected);
    b.title=label+' · '+name+' · '+s.distance_A+' Å';b.setAttribute('aria-label',b.title);
    const bg=label==='Routine'?'#edf5fa':label==='Caution'?'#fff1cd':'#ffedf2';
    const ink=label==='Routine'?'#174665':label==='Caution'?'#844100':'#89203f';
    b.style.cssText='background:'+bg+';color:'+ink+';border-color:'+ink+';font-weight:650;font-size:13px';
    if(mode==='steps'&&i===selected)b.style.boxShadow='0 0 0 2px white,0 0 0 4px #086b70';
    buttons.append(b)
   });
   const head=make('div',null,'line');
   head.append(make('h3',v.label+' · '+m.name),make('strong',(m.steps.length-counts.Outside)+' / '+m.steps.length+' within limit'));
   box.append(head,make('p',counts.Routine+' routine · '+counts.Caution+' caution · '+counts.Outside+' outside','note'));
   if(buttons.childElementCount)box.append(buttons);
   const cell=m.packing.status==='UNMEASURED'?'cell unmeasured':m.packing.below_2_2+' external';
   box.append(make('p','AutoRefine '+m.stitch.autorefine+' · '+m.stitch.above_ordinary_recognition+
    ' above '+policy.ordinary_recognition_A+' Å · Short contacts · '+m.in_molecule.below_2_2+' internal, '+cell,'note'));
   out.append(box)
  }
 }
 drawStarts()
}
