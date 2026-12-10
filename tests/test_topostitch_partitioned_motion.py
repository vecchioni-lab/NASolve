"""Mixed rigid/flexible coordinates retain fixed atoms and periodic forces."""
from dataclasses import replace
import math
import pickle
import pytest
from nasolve.topostitch_transport import CoordinateMask,TaperedMotion,CartesianImage,IDENTITY_IMAGE,expand_sites,accumulate_image_gradients
from nasolve.topostitch_partitioned_motion import PartitionedMotion


def example():
    points=((1.,0.,0.),(2.,1.,0.),(1.,1.,2.),(-2.,0.,1.),(-1.,2.,1.),(-2.,1.,3.),(3.,-2.,1.),(-3.,-1.,2.),(8.,9.,10.))
    mask=CoordinateMask(points,(7,2,4,0,6,5,1,3),20.)
    def part(ids,origin):
        return TaperedMotion(CoordinateMask(points,ids,20.),origin,tuple(1. if i in ids else 0. for i in range(9)),'a'*64)
    return PartitionedMotion(mask,(part((2,0,1),(1.,0.,0.)),part((5,3,4),(-2.,0.,1.))),(7,6),'a'*64)


def test_mixed_motion_retains_each_core_and_exact_held_coordinates():
    m=example();assert m.parameter_count==18
    assert m.displacements([0.]*18)==(0.,)*24
    assert m.mask.expand(m.displacements([0.]*18))==m.mask.reference
    p=[15.,-7.,3.,.1,-.2,.3,-11.,9.,6.,-.1,.05,.2,.12,.03,-.08,-.04,.07,.09]
    result=m.mask.expand(m.displacements(p))
    assert result[8]==m.mask.reference[8]
    for part in m.rigid_parts:
        for a in part.mask.indices:
            for b in part.mask.indices:
                assert math.dist(result[a],result[b])==pytest.approx(math.dist(m.mask.reference[a],m.mask.reference[b]),abs=1e-12)
    assert result[7]==pytest.approx(tuple(x+y for x,y in zip(m.mask.reference[7],p[12:15])))
    assert result[6]==pytest.approx(tuple(x+y for x,y in zip(m.mask.reference[6],p[15:18])))


@pytest.mark.parametrize('p',[[0.]*18,[15.,-7.,3.,.1,-.2,.3,-11.,9.,6.,-.1,.05,.2,.12,.03,-.08,-.04,.07,.09]])
def test_complete_pullback_matches_energy_with_two_explicit_images(p):
    m=example()
    images=(CartesianImage(((0.,-1.,0.),(1.,0.,0.),(0.,0.,1.)),(3.,-2.,1.)),
            CartesianImage(((0.,1.,0.),(-1.,0.,0.),(0.,0.,1.)),(-4.,2.,-1.)))
    contacts=[((0,images[0]),(3,IDENTITY_IMAGE)),((2,images[1]),(6,IDENTITY_IMAGE)),
              ((7,IDENTITY_IMAGE),(8,IDENTITY_IMAGE)),((1,IDENTITY_IMAGE),(5,images[0]))]
    def evaluate(parameters):
        xyz=m.mask.expand(m.displacements(parameters));energy=0.;refs=[];grad=[]
        for left,right in contacts:
            a,b=expand_sites(xyz,(left,right));delta=tuple(x-y for x,y in zip(a,b));energy+=sum(x*x for x in delta)/2
            refs.extend((left,right));grad.extend((delta,tuple(-x for x in delta)))
        full=accumulate_image_gradients(len(xyz),refs,grad)
        return energy,m.pullback(parameters,m.mask.project(full))
    _,gradient=evaluate(p)
    for i in range(m.parameter_count):
        step=1e-5;plus=list(p);minus=list(p);plus[i]+=step;minus[i]-=step
        numerical=(evaluate(plus)[0]-evaluate(minus)[0])/(2*step)
        assert gradient[i]==pytest.approx(numerical,abs=3e-8)


@pytest.mark.parametrize('fault',['overlap','missing','extra','duplicate_free','bool_index','reference','cap','source','taper','empty_parts','empty_free'])
def test_partition_refuses_ambiguous_or_mismatched_parts(fault):
    m=example();parts=m.rigid_parts;free=m.flexible_indices
    if fault=='overlap':free=(7,0)
    elif fault=='missing':free=(7,)
    elif fault=='extra':free=(7,6,8)
    elif fault=='duplicate_free':free=(7,7,6)
    elif fault=='bool_index':free=(True,6)
    elif fault=='reference':parts=(replace(parts[0],mask=replace(parts[0].mask,reference=tuple((x+.1,y,z) for x,y,z in m.mask.reference))),parts[1])
    elif fault=='cap':parts=(replace(parts[0],mask=replace(parts[0].mask,max_displacement_angstrom=19.)),parts[1])
    elif fault=='source':parts=(replace(parts[0],source_model_sha256='b'*64),parts[1])
    elif fault=='taper':parts=(replace(parts[0],weights=tuple(w*.5 for w in parts[0].weights)),parts[1])
    elif fault=='empty_parts':parts=()
    elif fault=='empty_free':free=()
    with pytest.raises(ValueError):PartitionedMotion(m.mask,parts,free,m.source_model_sha256)


@pytest.mark.parametrize('fault',['short','long','nan','bool','rigid_overcap','free_overcap'])
def test_parameters_and_pullback_cannot_bypass_motion_guards(fault):
    m=example();p=[0.]*18
    if fault=='short':p.pop()
    elif fault=='long':p.append(0.)
    elif fault=='nan':p[0]=float('nan')
    elif fault=='bool':p[12]=True
    elif fault=='rigid_overcap':p[3]=20.001
    elif fault=='free_overcap':p[12]=20.001
    with pytest.raises(ValueError):m.displacements(p)
    with pytest.raises(ValueError):m.pullback(p,[0.]*24)


def test_gradient_shape_finiteness_and_caller_detachment():
    m=example();parts=list(m.rigid_parts);free=list(m.flexible_indices)
    copy=PartitionedMotion(m.mask,parts,free,'a'*64);parts.clear();free.reverse()
    assert copy==m and pickle.loads(pickle.dumps(copy))==m
    for bad in ([0.]*23,[0.]*25,[float('inf')]+[0.]*23,[True]+[0.]*23):
        with pytest.raises(ValueError):m.pullback([0.]*18,bad)
    for digest in (None,'x','b'*64):
        with pytest.raises(ValueError):replace(m,source_model_sha256=digest)


def test_global_mask_order_does_not_reassign_parameters_or_gradients():
    m=example();reordered=replace(m,mask=replace(m.mask,indices=tuple(reversed(m.mask.indices))))
    p=[.2*i for i in range(18)];full=[tuple(.1*i+j for j in range(3)) for i in range(9)]
    assert reordered.mask.expand(reordered.displacements(p))==m.mask.expand(m.displacements(p))
    assert reordered.pullback(p,reordered.mask.project(full))==m.pullback(p,m.mask.project(full))


def test_new_arithmetic_does_not_widen_existing_native_motion_admission():
    from nasolve.topostitch_native_recipe import NativeMaskedObjective
    from nasolve.topostitch_trial import run_native_motion_trial
    m=example()
    objective=object.__new__(NativeMaskedObjective)
    objective._mask=m.mask
    with pytest.raises(ValueError,match='Motion must bind'):
        objective.evaluate_motion(m,[0.]*18)
    with pytest.raises(ValueError,match='source-bound TaperedMotion'):
        run_native_motion_trial(lambda p:None,m,initial_parameters=[0.]*18,
                                max_iterations=1,max_optimizer_calls=1,max_evaluations=60)


def test_bounded_ray_reaches_one_declared_scalar_target():
    from nasolve.topostitch_partitioned_motion import continue_partitioned_ray
    m=example();direction=[0.]*18;direction[2]=30.;direction[12]=.2
    def angle(x):return math.degrees(math.atan2(x[1][1]-x[0][1],x[1][0]-x[0][0]))
    result=continue_partitioned_ray(m,direction,angle,target_delta=5.,max_scale=.5,max_evaluations=20,value_tolerance=1e-8)
    assert result['status']=='TARGET_REACHED' and result['scale']==pytest.approx(1/6,abs=1e-10)
    assert result['observed_delta']==pytest.approx(5.,abs=1e-8)
    assert result['evaluations']<=20 and result['optimization'] is False
    assert result['parameters']==pytest.approx([x/6 for x in direction])


def test_ray_never_promotes_a_failed_bracket_or_exhausted_budget():
    from nasolve.topostitch_partitioned_motion import continue_partitioned_ray
    m=example();direction=[0.]*18;direction[12]=1.
    fn=lambda xyz:(xyz[7][0]-m.mask.reference[7][0])**2
    absent=continue_partitioned_ray(m,direction,fn,target_delta=2.,max_scale=1.,max_evaluations=20,value_tolerance=1e-8)
    assert absent['status']=='TARGET_NOT_BRACKETED' and absent['parameters'] is None
    capped=continue_partitioned_ray(m,direction,fn,target_delta=.3,max_scale=1.,max_evaluations=3,value_tolerance=1e-8)
    assert capped['status']=='EVALUATION_LIMIT' and capped['evaluations']==3 and capped['parameters'] is None


@pytest.mark.parametrize('fault',['zero_direction','negative_scale','bad_target','nonfinite_measure','overcap','changing_measure'])
def test_ray_refuses_invalid_inputs_or_unrepeatable_measurement(fault):
    from nasolve.topostitch_partitioned_motion import continue_partitioned_ray
    m=example();direction=[0.]*18;direction[12]=1.;scale=1.;target=.2;counter=0
    def measure(xyz):
        nonlocal counter
        counter+=1
        if fault=='nonfinite_measure':return float('nan')
        return xyz[7][0]+(counter*.001 if fault=='changing_measure' else 0.)
    if fault=='zero_direction':direction=[0.]*18
    elif fault=='negative_scale':scale=-1.
    elif fault=='bad_target':target=True
    elif fault=='overcap':scale=21.
    if fault=='changing_measure':
        result=continue_partitioned_ray(m,direction,measure,target_delta=target,max_scale=scale,max_evaluations=20,value_tolerance=1e-8)
        assert result['status']!='TARGET_REACHED' and result['parameters'] is None
    else:
        with pytest.raises(ValueError):continue_partitioned_ray(m,direction,measure,target_delta=target,max_scale=scale,max_evaluations=20,value_tolerance=1e-8)


def join_example():
    from nasolve.topostitch_partitioned_motion import DisjointJoinRetraction
    ref=((0.,0.,0.),(2.,0.,0.),(0.,4.,0.),(0.,6.,0.),(4.,4.,0.),(6.,4.,0.),(8.,9.,10.))
    return DisjointJoinRetraction(ref,(0,1,3,4,6),((0,1,2.),(2,3,2.),(4,5,2.)))


def test_finite_join_correction_retains_midpoint_held_ends_and_unrelated_motion():
    r=join_example();p=((.2,.3,0.),(2.4,.7,.1),(0.,4.,0.),(.3,6.4,.2),(3.5,4.4,-.2),(6.,4.,0.),(8.2,9.1,10.))
    out=r.apply(p)
    assert r.apply(r.reference)==r.reference
    assert out[2]==p[2] and out[5]==p[5] and out[6]==p[6]
    assert tuple((a+b)/2 for a,b in zip(out[0],out[1]))==pytest.approx(tuple((a+b)/2 for a,b in zip(p[0],p[1])),abs=1e-14)
    for a,b,length in r.joins:
        assert math.dist(p[a],p[b])!=pytest.approx(length,abs=1e-3) # raw step needs correction
        assert math.dist(out[a],out[b])==pytest.approx(length,abs=1e-14)
    for a,b in zip(r.apply(out),out):assert a==pytest.approx(b,abs=1e-14)


@pytest.mark.parametrize('at_reference',[True,False])
def test_join_pullback_matches_finite_difference_and_removes_radial_force(at_reference):
    r=join_example();p=[list(x) for x in r.reference]
    if not at_reference:
        for i in r.flexible_indices:p[i]=[v+.1*(i+1)*(k+1) for k,v in enumerate(p[i])]
    force=tuple((.2*i+1.,.3*i-.7,-.4*i+.2) for i in range(len(p)))
    grad=r.pullback(p,force)
    assert grad[2]==grad[5]==(0.,0.,0.)
    for i in r.flexible_indices:
        for k in range(3):
            plus=[x[:] for x in p];minus=[x[:] for x in p];plus[i][k]+=1e-5;minus[i][k]-=1e-5
            def energy(x):return sum(a*b for row,g in zip(r.apply(x),force) for a,b in zip(row,g))
            assert grad[i][k]==pytest.approx((energy(plus)-energy(minus))/2e-5,abs=3e-9)
    radial=[(0.,0.,0.)]*len(p);v=tuple(a-b for a,b in zip(p[0],p[1]));radial[0]=v;radial[1]=tuple(-x for x in v)
    result=r.pullback(p,radial)
    assert max(abs(x) for row in result for x in row)<1e-14


@pytest.mark.parametrize('fault',['overlap','reversed_duplicate','no_flexible','bad_length','length_mismatch','bool_index','bool_length','bad_tolerance','empty','nonfinite_reference'])
def test_join_definition_refuses_ambiguous_or_unbound_geometry(fault):
    from nasolve.topostitch_partitioned_motion import DisjointJoinRetraction
    r=join_example();ref=r.reference;ids=r.flexible_indices;joins=list(r.joins);tolerance=1e-8
    if fault=='overlap':joins.append((1,6,1.))
    elif fault=='reversed_duplicate':joins.append((1,0,2.))
    elif fault=='no_flexible':ids=(6,)
    elif fault=='bad_length':joins[0]=(0,1,float('nan'))
    elif fault=='length_mismatch':joins[0]=(0,1,2.01)
    elif fault=='bool_index':joins[0]=(False,1,2.)
    elif fault=='bool_length':joins[0]=(0,1,True)
    elif fault=='bad_tolerance':tolerance=True
    elif fault=='empty':joins=[]
    elif fault=='nonfinite_reference':ref=((float('inf'),0.,0.),)+ref[1:]
    with pytest.raises(ValueError):DisjointJoinRetraction(ref,ids,joins,original_tolerance_A=tolerance)


@pytest.mark.parametrize('fault',['held','collapsed','short','nan','force_shape','force_nan'])
def test_join_correction_and_pullback_refuse_invalid_proposals(fault):
    r=join_example();p=list(r.reference);force=[(0.,0.,0.)]*len(p)
    if fault=='held':p[2]=(.1,4.,0.)
    elif fault=='collapsed':p[0]=p[1]
    elif fault=='short':p.pop()
    elif fault=='nan':p[6]=(float('nan'),0.,0.)
    elif fault=='force_shape':force.pop()
    elif fault=='force_nan':force[6]=(float('nan'),0.,0.)
    if not fault.startswith('force'):
        with pytest.raises(ValueError):r.apply(p)
    with pytest.raises(ValueError):r.pullback(p,force)


def test_join_geometry_is_detached_and_does_not_claim_displacement_admission():
    from nasolve.topostitch_partitioned_motion import DisjointJoinRetraction
    r=join_example();ref=[list(p) for p in r.reference];ids=list(r.flexible_indices);joins=[list(j) for j in r.joins]
    copy=DisjointJoinRetraction(ref,ids,joins);ref[0][0]=9.;ids.clear();joins.clear()
    assert copy==r and pickle.loads(pickle.dumps(copy))==r
    # Rechecking the physical mask after correction is mandatory: normalization
    # about one held atom can push an otherwise in-bound trial out of the ball.
    ref=((0.,0.,0.),(2.,0.,0.));mask=CoordinateMask(ref,(1,),1.)
    r=DisjointJoinRetraction(ref,(1,),((0,1,2.),))
    p=((0.,0.,0.),(1.5,math.sqrt(.75),0.));mask.displacements(p)
    out=r.apply(p)
    with pytest.raises(ValueError,match='bound'):mask.displacements(out)


def test_join_correction_composes_with_partitioned_motion_and_image_forces():
    from nasolve.topostitch_partitioned_motion import DisjointJoinRetraction
    m=example();r=DisjointJoinRetraction(m.mask.reference,m.flexible_indices,((6,7,math.dist(m.mask.reference[6],m.mask.reference[7])),))
    p=[.07*i for i in range(m.parameter_count)]
    image=CartesianImage(((0.,-1.,0.),(1.,0.,0.),(0.,0.,1.)),(3.,-2.,1.))
    refs=((6,image),(0,IDENTITY_IMAGE),(7,IDENTITY_IMAGE),(3,image))
    def evaluate(q):
        raw=m.mask.expand(m.displacements(q));xyz=r.apply(raw);m.mask.displacements(xyz)
        sites=expand_sites(xyz,refs);energy=sum(x*x for row in sites for x in row)/2
        full=accumulate_image_gradients(len(xyz),refs,sites)
        return energy,m.pullback(q,m.mask.project(r.pullback(raw,full)))
    _,g=evaluate(p)
    for i in range(len(p)):
        plus=list(p);minus=list(p);plus[i]+=1e-5;minus[i]-=1e-5
        assert g[i]==pytest.approx((evaluate(plus)[0]-evaluate(minus)[0])/2e-5,abs=3e-8)


def test_join_preserves_reference_length_not_tolerance_nearby_original_target():
    from nasolve.topostitch_partitioned_motion import DisjointJoinRetraction
    r=DisjointJoinRetraction(((0.,0.,0.),(2.,0.,0.)),(0,1),((0,1,2.+1e-9),))
    result=r.apply(((.2,.1,0.),(2.4,.3,0.)))
    assert math.dist(*result)==pytest.approx(2.,abs=1e-14)
    assert abs(math.dist(*result)-(2.+1e-9))>5e-10


def corrected_example(original_bound=20.,stage_shift=0.):
    from nasolve.topostitch_partitioned_motion import DisjointJoinRetraction, JoinCorrectedMotion
    m=example();original=replace(m.mask,max_displacement_angstrom=original_bound)
    if stage_shift:
        points=tuple((p[0]+stage_shift,p[1],p[2]) if i in m.mask.indices else p for i,p in enumerate(m.mask.reference))
        parts=tuple(replace(part,mask=replace(part.mask,reference=points)) for part in m.rigid_parts)
        m=replace(m,mask=replace(m.mask,reference=points),rigid_parts=parts)
    r=DisjointJoinRetraction(m.mask.reference,m.flexible_indices,((6,7,math.dist(original.reference[6],original.reference[7])),))
    return JoinCorrectedMotion(m,r,original)


def test_corrected_motion_owns_final_original_bound_after_reanchoring():
    c=corrected_example(original_bound=.15,stage_shift=.1)
    assert c.points([0.]*18)==c.motion.mask.reference
    q=[0.]*18;q[12]=q[15]=.1
    # Raw/stage motion is legal, but the physical endpoint would be0.2 A away.
    c.motion.displacements(q)
    with pytest.raises(ValueError,match='bound'):c.points(q)
    with pytest.raises(ValueError,match='bound'):c.pullback(q,[(0.,0.,0.)]*9)


def test_corrected_motion_checks_physical_return_not_raw_construction():
    c=corrected_example(original_bound=.1)
    a,b=6,7;ref=c.motion.mask.reference;length=math.dist(ref[a],ref[b]);u=tuple((x-y)/length for x,y in zip(ref[a],ref[b]))
    q=[0.]*18
    for j,i in enumerate(c.motion.flexible_indices):
        q[12+3*j:15+3*j]=[.3*x*(1 if i==a else -1) for x in u]
    raw=c.motion.mask.expand(c.motion.displacements(q))
    with pytest.raises(ValueError,match='bound'):c.original_mask.displacements(raw)
    corrected=c.points(q)
    assert max(math.dist(x,y) for x,y in zip(corrected,ref))<1e-14
    assert c.original_mask.displacements(corrected)==pytest.approx([0.]*24,abs=1e-14)


def test_corrected_motion_pullback_matches_finite_differences_without_widening_native_admission():
    from nasolve.topostitch_native_recipe import NativeMaskedObjective
    c=corrected_example();p=[.07*i for i in range(18)];force=[(.2*i+1.,.4*i-.3,-.1*i+.7) for i in range(9)]
    g=c.pullback(p,force)
    def energy(q):return sum(x*f for row,v in zip(c.points(q),force) for x,f in zip(row,v))
    for i in range(18):
        plus=list(p);minus=list(p);plus[i]+=1e-5;minus[i]-=1e-5
        assert g[i]==pytest.approx((energy(plus)-energy(minus))/2e-5,abs=3e-8)
    objective=object.__new__(NativeMaskedObjective);objective._mask=c.motion.mask
    with pytest.raises(ValueError,match='Motion must bind'):objective.evaluate_motion(c,p)


@pytest.mark.parametrize('fault',['mask_indices','fixed_reference','stage_over_original_cap','join_reference','flexible_assignment','original_join_length','wrong_type'])
def test_corrected_motion_refuses_mismatched_original_or_stage_context(fault):
    from nasolve.topostitch_partitioned_motion import DisjointJoinRetraction,JoinCorrectedMotion
    c=corrected_example();m=c.motion;r=c.retraction;o=c.original_mask
    if fault=='mask_indices':o=replace(o,indices=o.indices[:-1])
    elif fault=='fixed_reference':o=replace(o,reference=o.reference[:-1]+((8.,9.,10.1),))
    elif fault=='stage_over_original_cap':
        with pytest.raises(ValueError,match='bound'):corrected_example(original_bound=.05,stage_shift=.1)
        return
    elif fault=='join_reference':r=replace(r,reference=tuple((x+.1,y,z) for x,y,z in r.reference))
    elif fault=='flexible_assignment':r=replace(r,flexible_indices=(7,6,8))
    elif fault=='original_join_length':
        points=list(o.reference);points[6]=(points[6][0]+.05,*points[6][1:]);o=replace(o,reference=tuple(points))
    elif fault=='wrong_type':m=None
    with pytest.raises(ValueError):JoinCorrectedMotion(m,r,o)


@pytest.mark.parametrize('limiting_mask',['original','stage'])
def test_corrected_motion_rechecks_a_cap_after_length_normalization(limiting_mask):
    from nasolve.topostitch_partitioned_motion import DisjointJoinRetraction,JoinCorrectedMotion
    ref=((5.,0.,0.),(5.,1.,0.),(5.,0.,1.),(2.,0.,0.),(0.,0.,0.))
    stage_bound=1. if limiting_mask=='stage' else 3.
    mask=CoordinateMask(ref,(0,1,2,3),stage_bound)
    part=TaperedMotion(CoordinateMask(ref,(0,1,2),stage_bound),ref[0],(1.,1.,1.,0.,0.),'a'*64)
    m=PartitionedMotion(mask,(part,),(3,),'a'*64)
    r=DisjointJoinRetraction(ref,(3,),((3,4,2.),))
    c=JoinCorrectedMotion(m,r,replace(mask,max_displacement_angstrom=1. if limiting_mask=='original' else 10.))
    q=[0.]*6+[-.5,math.sqrt(.75),0.]
    raw=m.mask.expand(m.displacements(q))
    assert math.dist(raw[3],ref[3])==pytest.approx(1.)
    assert math.dist(r.apply(raw)[3],ref[3])>1.03
    with pytest.raises(ValueError,match='bound'):c.points(q)
    with pytest.raises(ValueError,match='bound'):c.pullback(q,[(0.,0.,0.)]*5)


def anchored_example():
    from nasolve.topostitch_partitioned_motion import AnchoredJoinRetraction,JoinCorrectedMotion
    m=example();ref=m.mask.reference
    joins=[(i,0,math.dist(ref[i],ref[0])) for i in m.flexible_indices]
    r=AnchoredJoinRetraction(ref,m.flexible_indices,joins)
    return JoinCorrectedMotion(m,r,m.mask)


def test_anchored_joins_follow_repeated_carried_anchor_without_deforming_core():
    c=anchored_example();m=c.motion;ref=m.mask.reference
    assert c.points([0.]*18)==ref
    q=[12.,-9.,5.,.2,-.1,.3]+[0.]*6+[.1,.2,-.1,-.2,.1,.05]
    raw=m.mask.expand(m.displacements(q));out=c.points(q)
    for i in range(9):
        if i not in m.flexible_indices:assert out[i]==raw[i]
    for i in m.flexible_indices:
        assert math.dist(out[i],out[0])==pytest.approx(math.dist(ref[i],ref[0]),abs=1e-13)
    assert out[0]!=ref[0] and out[8]==ref[8]


def test_anchored_shared_anchor_collects_both_endpoint_forces():
    c=anchored_example();q=[.07*i for i in range(18)]
    force=[(0.,0.,0.)]*9;force[6]=(.3,-.7,1.1);force[7]=(-.2,.4,.9)
    raw=c.motion.mask.expand(c.motion.displacements(q));full=c.retraction.pullback(raw,force)
    assert math.hypot(*full[0])>0.1
    for axis in range(3):
        assert sum(row[axis] for row in full)==pytest.approx(sum(row[axis] for row in force),abs=1e-14)
    gradient=c.pullback(q,force)
    def energy(p):return sum(x*g for row,f in zip(c.points(p),force) for x,g in zip(row,f))
    for i in range(18):
        plus=list(q);minus=list(q);plus[i]+=1e-5;minus[i]-=1e-5
        assert gradient[i]==pytest.approx((energy(plus)-energy(minus))/2e-5,abs=3e-8)


def test_anchored_map_full_derivative_and_unjoined_atom_passthrough():
    from nasolve.topostitch_partitioned_motion import AnchoredJoinRetraction
    ref=((0.,0.,0.),(2.,0.,0.),(0.,3.,0.),(4.,5.,6.))
    r=AnchoredJoinRetraction(ref,(1,2,3),[(1,0,2.),(2,0,3.)])
    points=[[.2,.3,-.1],[2.3,.7,.2],[-.4,3.1,.1],[5.,6.,7.]]
    force=[(.4,-.2,.5),(.3,.7,-.9),(-.5,.4,.1),(2.,3.,4.)];g=r.pullback(points,force)
    assert r.apply(points)[3]==tuple(points[3]) and g[3]==force[3]
    def energy(p):return sum(x*f for a,b in zip(r.apply(p),force) for x,f in zip(a,b))
    for i in range(4):
        for j in range(3):
            plus=[p[:] for p in points];minus=[p[:] for p in points];plus[i][j]+=1e-5;minus[i][j]-=1e-5
            assert g[i][j]==pytest.approx((energy(plus)-energy(minus))/2e-5,abs=3e-8)


def test_anchored_map_keeps_reference_length_not_nearby_supplied_ideal_and_copies_inputs():
    from nasolve.topostitch_partitioned_motion import AnchoredJoinRetraction
    ref=[[1000.,-1000.,1000.],[1002.,-1000.,1000.]];free=[1];joins=[[1,0,2.+1e-9]]
    r=AnchoredJoinRetraction(ref,free,joins)
    ref[0][0]=0.;free.clear();joins[0][2]=99.
    assert r.apply(r.reference)==r.reference
    out=r.apply(((1000.2,-999.8,1000.1),(1002.1,-999.3,1000.3)))
    assert math.dist(*out)==pytest.approx(2.,abs=2e-13)
    assert pickle.loads(pickle.dumps(r))==r


@pytest.mark.parametrize('fault',['repeat_flexible','anchor_is_flexible','same_atom','bad_length','bool_index','missing_flexible','empty_joins','invalid_tolerance'])
def test_anchored_map_refuses_coupled_or_invalid_ownership(fault):
    from nasolve.topostitch_partitioned_motion import AnchoredJoinRetraction
    ref=((0.,0.,0.),(2.,0.,0.),(0.,3.,0.));free=(1,2);joins=[(1,0,2.),(2,0,3.)];tol=1e-8
    if fault=='repeat_flexible':joins.append((1,0,2.))
    elif fault=='anchor_is_flexible':joins[0]=(1,2,math.sqrt(13.))
    elif fault=='same_atom':joins[0]=(1,1,2.)
    elif fault=='bad_length':joins[0]=(1,0,2.1)
    elif fault=='bool_index':joins[0]=(True,0,2.)
    elif fault=='missing_flexible':free=(2,)
    elif fault=='empty_joins':joins=[]
    elif fault=='invalid_tolerance':tol=float('inf')
    with pytest.raises(ValueError):AnchoredJoinRetraction(ref,free,joins,original_tolerance_A=tol)


def test_anchored_map_refuses_collapsed_proposal_and_incomplete_gradient():
    c=anchored_example();r=c.retraction;points=list(r.reference);points[6]=points[0]
    with pytest.raises(ValueError,match='Collapsed'):r.apply(points)
    with pytest.raises(ValueError,match='Collapsed'):r.pullback(points,[(0.,0.,0.)]*9)
    with pytest.raises(ValueError):r.pullback(r.reference,[(0.,0.,0.)]*8)


def test_anchored_composition_rechecks_final_original_cap_with_zero_forces():
    from nasolve.topostitch_partitioned_motion import AnchoredJoinRetraction,JoinCorrectedMotion
    ref=((0.,0.,0.),(0.,1.,0.),(0.,0.,1.),(2.,0.,0.));mask=CoordinateMask(ref,(0,1,2,3),3.)
    part=TaperedMotion(CoordinateMask(ref,(0,1,2),3.),ref[0],(1.,1.,1.,0.),'a'*64)
    m=PartitionedMotion(mask,(part,),(3,),'a'*64);r=AnchoredJoinRetraction(ref,(3,),[(3,0,2.)])
    c=JoinCorrectedMotion(m,r,replace(mask,max_displacement_angstrom=1.))
    q=[0.]*6+[-.5,math.sqrt(.75),0.]
    with pytest.raises(ValueError,match='bound'):c.points(q)
    with pytest.raises(ValueError,match='bound'):c.pullback(q,[(0.,0.,0.)]*4)
