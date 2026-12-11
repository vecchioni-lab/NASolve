import copy
import math
import pytest
from nasolve.topostitch_end_motion import describe_end_frame_offset

A=dict(origin=[0.,0.,0.],x=[1.,0.,0.],y=[0.,1.,0.],z=[0.,0.,1.])
B=dict(origin=[0.,0.,10.],x=[1.,0.,0.],y=[0.,-1.,0.],z=[0.,0.,-1.])
def report(a=A,b=B):return describe_end_frame_offset(a,b,convention='test explicit outward z / labelled x')
def rotate(f,axis,angle,shift=(0,0,0)):
    c,s=math.cos(angle),math.sin(angle);u=axis
    def go(v):
        cross=[u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]];dot=sum(x*y for x,y in zip(u,v))
        return [c*v[i]+s*cross[i]+(1-c)*dot*u[i] for i in range(3)]
    out={k:go(v) for k,v in f.items()};out['origin']=[x+y for x,y in zip(out['origin'],shift)];return out
def test_separation_is_not_misreported_as_a_repair_error():
    r=report();assert r['source_components_angstrom']==dict(radial=0,tangential=0,axial=10)
    assert r['facing_axis_angle_degrees']==pytest.approx(0);assert r['signed_twist_after_axis_alignment_degrees']==pytest.approx(0)
    assert r['ideal_connection_reference'] is None and r['repair_error_evaluated'] is False
def test_lateral_and_axial_are_distinct_with_signed_projections():
    b=copy.deepcopy(B);b['origin']=[3.,-4.,-2.];r=report(b=b)
    assert r['source_components_angstrom']==dict(radial=3,tangential=-4,axial=-2);assert r['source_lateral_angstrom']==5
@pytest.mark.parametrize('twist',[-130,-30,0,25,165])
def test_known_swing_then_twist_recovers_twist(twist):
    # Rotate radial phase in the source plane then tip the complete target frame.
    b=rotate(B,[0,0,1],math.radians(twist));b=rotate(b,[0,1,0],math.radians(37));r=report(b=b)
    assert r['facing_axis_angle_degrees']==pytest.approx(37);assert r['signed_twist_after_axis_alignment_degrees']==pytest.approx(twist)
def test_common_proper_rotation_and_translation_change_no_scalar():
    b=rotate(B,[0,1,0],.4);b['origin']=[3,4,11];r=report(b=b);axis=[1/math.sqrt(3)]*3
    q=report(rotate(A,axis,1.1,[20,-50,15]),rotate(b,axis,1.1,[20,-50,15]))
    for k in ['separation_angstrom','source_lateral_angstrom','facing_axis_angle_degrees','signed_twist_after_axis_alignment_degrees']:assert q[k]==pytest.approx(r[k])
    assert q['source_components_angstrom']==pytest.approx(r['source_components_angstrom'])
def test_reciprocal_offsets_and_distance_are_consistent():
    b=rotate(B,[1,0,0],.3);r=report(b=b);q=report(b,A)
    assert q['source_components_angstrom']==pytest.approx(r['target_components_angstrom']);assert q['separation_angstrom']==pytest.approx(r['separation_angstrom'])
    assert q['facing_axis_angle_degrees']==pytest.approx(r['facing_axis_angle_degrees'])
def test_antipodal_facing_axes_do_not_get_an_arbitrary_twist():
    r=report(A,A);assert r['twist_status']=='UNDEFINED_ANTIPODAL_FACING_AXES';assert r['signed_twist_after_axis_alignment_degrees'] is None
@pytest.mark.parametrize('change',[dict(x=[2,0,0]),dict(x=[-1,0,0]),dict(origin=[float('nan'),0,0]),dict(z=[0,1,0])])
def test_invalid_frames_refuse_instead_of_silent_repair(change):
    f={**A,**change}
    with pytest.raises(ValueError):report(f,B)
def test_empty_convention_refuses():
    with pytest.raises(ValueError):describe_end_frame_offset(A,B,convention='')
