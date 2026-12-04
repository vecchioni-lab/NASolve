#!/usr/bin/env python3
"""Render the Willow/Pine milestone figure from retained evidence + roadmap status.

Documentation only. Requires matplotlib; no NASolve runtime dependency.
SVG retains editable text. Optional --png writes a local raster preview.
"""
import argparse
import json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

ROOT = Path(__file__).resolve().parents[2]
EVENTS = [
 ('18 Nov', 'See the model in density',
  ['Rotate the backbone and compare saved maps.', 'Separate map choice from the model being viewed.'],
  'E_BACKBONE_DENSITY_PRESENTATION', 'Inspection component',
  'One graph, two kinds of change',
  ['Physical connectivity and crystal representation', 'stay distinct: an ASU cut is not a new nick.'],
  None, 'Design contract'),
 ('27–30 Nov', 'Recover after a real recut',
  ['Two crystal connections; 862 identities retained.', 'Ordinary recovery runs, with geometry/map review.'],
  'E_THREE_CYCLE_ORDINARY_RECOVERY', 'Bounded native result',
  'Reopen the exact refined child',
  ['Installed cut comparison and saved preference.', 'Authenticated history; viewed ≠ selected.'],
  'E_INSTALLED_CHILD_VIEW_CLI', 'Installed inspection · W319 / W324'),
 ('1–2 Dec', 'Keep failed moves from replacing good ones',
  ['Check actual scored coordinates and original limits.', 'Retain the last accepted model when recovery stops.'],
  'E_RECOVERY_FINITE_STEP_LIMIT', 'Experimental driver · W364–W366',
  'Qualify shared owners',
  ['Main integration: 15,083 tests at the frozen revision.', 'Later focused checks are not another full-suite pass.'],
  'E_PUBLISHED_MAIN_COMPATIBILITY_W337', 'Integration evidence · W337'),
 ('3 Dec', 'Construct and retain a substantial bend',
  ['Nine pairs: about 30° imposed, about 28° recovered.', 'All 16 joins retained; explicit artificial endpoints.'],
  'E_SECOND_PLANE_BEND_RECOVERY', 'Geometry control · W389–W395',
  'Check the right physical partners',
  ['Drawing-declared crossings beat close wrong ends.', 'A plausible placement still needs topology checks.'],
  'E_PHYSICAL_JUNCTION_IDENTITY', 'Source-bound control · W396'),
 ('4 Dec', 'Let refinement accommodate the construction',
  ['Anchors retain intent while bases/backbone relax.', 'Pairing improves partly; residual sugar strain stays visible.'],
  'E_C1_ANCHOR_RELEASE_COMPARISON', 'Matched recovery · W405–W408',
  'Carry connection intent through a return',
  ['Two symmetry joins and five protected sites retained.', 'Willow refuses v14; pinned Birch reader accepts.'],
  'E_ORDINARY_RETURN_READER_COMPOSITION', 'W413 read-only composition · W411 installed inspector'),
]


def main():
 parser=argparse.ArgumentParser(description=__doc__)
 parser.add_argument('--svg',type=Path,default=Path(__file__).with_name('willow-pine-timeline.svg'))
 parser.add_argument('--png',type=Path)
 args=parser.parse_args()
 roadmap=json.loads((ROOT/'docs/topostitch-roadmap.json').read_text())
 evidence=roadmap['evidence']; statuses={r['id']:r['status'] for r in roadmap['milestones']}
 assert roadmap['human_updates']['current']>=409
 # Resolve the physical-junction control by its recorded update, not a guessed key.
 junction=next(k for k,v in evidence.items() if v.get('human_update')==396)
 fig=plt.figure(figsize=(16,13),facecolor='#f6f5f1')
 ax=fig.add_axes([0,0,1,1]);ax.set_xlim(0,1600);ax.set_ylim(1300,0);ax.axis('off')
 ink='#243844';muted='#596b73';teal='#267568';blue='#3b648b';amber='#99632e'
 def text(x,y,s,size=12,color=ink,weight='normal',**kw):
  return ax.text(x,y,s,fontsize=size,color=color,fontweight=weight,va='top',family='DejaVu Sans',**kw)
 def box(x,y,w,h,fill,edge):
  ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0,rounding_size=11',linewidth=.9,facecolor=fill,edgecolor=edge))
 text(45,30,'Willow / Pine',29,weight='bold')
 text(45,77,'From a connected model to a useful, inspectable refinement trial',17)
 text(45,111,'Established scope and next gates • 4 December 2026 • W413',11,color=muted)
 text(180,153,'TOPOSTITCH · CONSTRUCT & RECOVER',12,color=teal,weight='bold')
 text(880,153,'PINE · REPRESENT, INSPECT & HAND OFF',12,color=blue,weight='bold')
 ax.plot([104,104],[210,886],color='#bdc8c9',lw=2,zorder=0)
 for n,event in enumerate(EVENTS):
  date,t1,l1,e1,s1,t2,l2,e2,s2=event;y=188+n*145
  ax.scatter([104],[y+38],s=50,color=teal,zorder=3)
  text(34,y+67,date,11,color=muted)
  for x,title,lines,key,status,color in [(175,t1,l1,e1,s1,teal),(875,t2,l2,e2,s2,blue)]:
   box(x,y,665,126,'#ffffff','#d6deda')
   artist=text(x+19,y+15,title,15,weight='bold')
   if key:
    key=junction if key=='E_PHYSICAL_JUNCTION_IDENTITY' else key
    assert key in evidence
    artist.set_url('../'+evidence[key]['reference'].removeprefix('docs/'))
   else: artist.set_url('../topostitch.md#purpose-and-ownership')
   for i,line in enumerate(lines):text(x+19,y+46+i*22,line,12)
   text(x+19,y+99,status,10,color=color,weight='bold')
 text(45,935,'NEXT · Shared integration, in this order',17,weight='bold')
 steps=[('1  Couple the motion','Declare the original limits and movable regions.','Keep crossings, locked cages and adjacent geometry.', 'S04 / S05'),
        ('2  Recover in a genuine run','Import an unselected review child, then refine.','Keep observations / Free-R and construction intent.', 'S06 / S07'),
        ('3  Make review an ordinary task','Show proposed → ran → reviewed as distinct states.','Compare cuts; choose explicitly; preserve lineage.', 'P02 / P05')]
 for i,(title,l1,l2,ids) in enumerate(steps):
  x=45+i*515;box(x,974,495,140,'#f2eadf','#cfb997')
  text(x+17,990,title,15,weight='bold',color=amber)
  text(x+17,1023,l1,11);text(x+17,1047,l2,11)
  vals=[statuses[k] for k in ids.split(' / ')];assert all(v=='PARTIAL' for v in vals)
  text(x+17,1080,ids+' · partial; not end-to-end delivery',10,color=amber)
 text(45,1150,'Is Simon holding up the UI?  No.',17,weight='bold')
 text(45,1184,'The layout and state model are agreed. Engineering can connect the existing inspector and checkpoint owners.',12)
 text(45,1211,'Later human check: compare two cuts, identify nick versus seam, save/reopen a preference without selecting a model.',12)
 text(45,1255,'Scope: no general automatic closure, density-supported large-bend claim or persistent GUI claimed. Roadmap remains the status authority.',10,color=muted)
 plt.rcParams['svg.fonttype']='none'
 plt.rcParams['svg.hashsalt']='nasolve-willow-pine-timeline'
 args.svg.parent.mkdir(parents=True,exist_ok=True)
 fig.savefig(args.svg,format='svg',metadata={'Date':None,'Title':'Willow and Pine established milestones and integration gates'})
 args.svg.write_text('\n'.join(line.rstrip() for line in args.svg.read_text().splitlines())+'\n')
 if args.png:
  args.png.parent.mkdir(parents=True,exist_ok=True);fig.savefig(args.png,dpi=150)
 plt.close(fig)

if __name__=='__main__':main()
