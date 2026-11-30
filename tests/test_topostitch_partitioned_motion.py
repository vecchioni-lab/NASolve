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
