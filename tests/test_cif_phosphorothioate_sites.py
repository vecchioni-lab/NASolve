"""The ordinary site plan needs both real flanks and a separately declared sulfur hand."""
from math import dist

import pytest

from nasolve.cif_internal_phosphorothioate import prepare_internal_phosphorothioate
from nasolve.cif_linked_preparation import component_values
from nasolve.cif_phosphorothioate_sites import prepare_internal_phosphorothioate_sites
from nasolve.cif_stereochemistry_audit import _coordinates, _volume
from .test_cif_internal_phosphorothioate import CODE, sources
from .test_refinement_cif_links import table


def linkage(directory, start, first, second, ident, *, retained=None, sulfur=None, sign=1):
    two = "atom_1_comp_id atom_id_1 atom_2_comp_id atom_id_2"
    three = two + " atom_3_comp_id atom_id_3"
    cif = directory/(ident+".cif")
    content = ("data_link_list\n" + table("", "id comp_id_1 comp_id_2", [ident,first,second])
               + "data_link_"+ident+"\n"
               + table("_bond", "link_id "+two+" type value_dist value_dist_esd",
                       [ident,"1","O3'","2","P","single","1.61","0.02"]))
    if sulfur:
        angles = [[ident,"1","O3'","2","P","2",atom,"109","3"] for atom in ("O5'",retained,sulfur)]
        angles.append([ident,"1","C3'","1","O3'","2","P","121","3"])
        content += table("_angle", "link_id "+three+" value_angle value_angle_esd", *angles)
        content += table("_chir", "link_id atom_centre_comp_id atom_id_centre "+three+" volume_sign",
                         [ident,"2","P","1","O3'","2",retained,"2",sulfur,"positiv" if sign>0 else "negativ"])
    cif.write_text(content)
    phil = directory/(ident+".phil")
    phil.write_text(f"pdb_interpretation.apply_cif_link {{\n data_link = {ident}\n"
                    f" residue_selection_1 = chain D and resseq {start} and resname {first}\n"
                    f" residue_selection_2 = chain D and resseq {start+1} and resname {second}\n}}\n")
    return cif, phil


def case(tmp_path, *, leave="OP3", sulfur="S2P"):
    source, reference = sources(tmp_path,leave,sulfur)
    raw = component_values(source,CODE)
    xyz = _coordinates({k.lower():v for k,v in raw.items()},source=True)[1]
    elements = dict(zip(raw["_chem_comp_atom.atom_id"],raw["_chem_comp_atom.type_symbol"]))
    coordinate = dict(xyz)
    delta = [xyz[leave][j]-xyz["P"][j] for j in range(3)]
    length = dist(xyz[leave],xyz["P"])
    previous = [xyz["P"][j]+1.61*delta[j]/length for j in range(3)]
    coordinate["previous"] = previous
    volume = _volume(coordinate,"P",["previous","OP1",sulfur])
    sign = 1 if volume>0 else -1
    names = {"D:4":"positive" if sign>0 else "negative"}
    residues = [(3,"DG",{"O3'":("O",previous),"C3'":("C",[previous[0]+1.4,*previous[1:]])}),
                (4,CODE,{n:(e,xyz[n]) for n,e in elements.items() if e not in ("H","D") and n!=leave})]
    p = [xyz["O3'"][0]+1.61,*xyz["O3'"][1:]]
    next_atoms = {"P":("P",p), "OP1":("O",[p[0],p[1]+1.47,p[2]]),
                  "OP2":("O",[p[0],p[1],p[2]+1.47]), "O5'":("O",[p[0],p[1],p[2]-1.6])}
    residues.append((5,"DT",next_atoms))
    records = []
    for n,code,atoms in residues:
        for atom,(element,(x,y,z)) in atoms.items():
            records.append(f"ATOM  {len(records)+1:5d} {atom:>4} {code:>3} D{n:4d}    "
                           f"{x:8.3f}{y:8.3f}{z:8.3f}{1:6.2f}{20:6.2f}          {element:>2}")
    model=tmp_path/"model.pdb"
    model.write_text("\n".join(records)+"\nEND\n")
    sites=[dict(site="D:4",five_prime_state="linked",three_prime_state="linked",
                incoming_site="D:3",outgoing_site="D:5",symmetry_operation="x,y,z")]
    links=[linkage(tmp_path,3,"DG",CODE,"IN",retained="OP1",sulfur=sulfur,sign=sign),
           linkage(tmp_path,4,CODE,"DT","OUT")]
    return (source,reference,model,tmp_path/"prepared"),dict(code=CODE,contexts=sites,hands=names,link_inputs=links)


@pytest.mark.parametrize("leave,sulfur",[("OP3","S2P"),("OP2","SP")])
def test_materializes_only_projection_and_noop_modifications(tmp_path,leave,sulfur):
    args, opts = case(tmp_path,leave=leave,sulfur=sulfur)
    declaration=prepare_internal_phosphorothioate(*args[:2],CODE)
    result=prepare_internal_phosphorothioate_sites(*args,**opts)
    assert result["status"]=="PREPARED_REVIEW" and not result["automatic_adoption"]
    assert not result["component_preparation"].get("cif_text")
    plan,=result["sites"]
    assert plan["expected_native_group"]=="NON-POLYMER" and plan["source_polymer_type"]=="DNA LINKING"
    assert plan["expected_native_classification"]=="undetermined" and not plan["modification_id"]
    assert set(plan["site_geometry"]["sugar_hands"])=={"C1'","C3'","C4'"}
    assert plan["site_geometry"]["phosphorus"]["declared_hand"]==opts["hands"]["D:4"]
    assert set(p.name for p in args[-1].iterdir())=={
        "base_dictionary.cif","site_modifications.cif","site_modifications.phil","projected_D_4.cif"}
    assert (args[-1]/"base_dictionary.cif").read_text()==declaration["cif_text"]
    assert (args[-1]/"projected_D_4.cif").read_text()==declaration["cif_text"]
    assert (args[-1]/"site_modifications.phil").read_text()==""
    with pytest.raises(FileExistsError):
        prepare_internal_phosphorothioate_sites(*args,**opts)


@pytest.mark.parametrize("defect",["wrong_hand","wrong_cif_sign","missing_angle","extra_link","missing_flank",
                                   "symmetry","wrong_element","partial_site","flat_sugar","unoccupied",
                                   "other_sulfur","undeclared_instance","wrong_neighbor","unexpected_angle"])
def test_refuses_incomplete_or_ambiguous_geometry_before_creating_output(tmp_path,defect):
    args, opts=case(tmp_path)
    model=args[2]
    incoming,_=opts["link_inputs"][0]
    if defect=="wrong_hand":
        opts["hands"]["D:4"]="negative" if opts["hands"]["D:4"]=="positive" else "positive"
    elif defect=="wrong_cif_sign":
        c=incoming.read_text()
        incoming.write_text(c.replace("positiv","negativ") if "positiv" in c else c.replace("negativ","positiv"))
    elif defect=="missing_angle":
        incoming.write_text("\n".join(line for line in incoming.read_text().splitlines() if not line.startswith("IN 1 C3' 1 O3'"))+"\n")
    elif defect=="unexpected_angle":
        incoming.write_text(incoming.read_text().replace(" 2 S2P 109 3", " 2 C4' 109 3"))
    elif defect=="extra_link":
        opts["link_inputs"].append(opts["link_inputs"][0])
    elif defect=="missing_flank":
        opts["link_inputs"].pop()
    elif defect=="symmetry":
        opts["contexts"][0]["symmetry_operation"]="-x,-y,z"
    elif defect=="wrong_neighbor":
        opts["contexts"][0]["outgoing_site"]="D:6"
    elif defect=="other_sulfur":
        rows=model.read_text().splitlines()
        line=next(x for x in rows if x[17:20].strip()=="DT" and x[12:16].strip()=="OP2")
        rows[rows.index(line)]=line[:12]+" S2P"+line[16:76]+" S"
        model.write_text("\n".join(rows)+"\n")
    else:
        rows=model.read_text().splitlines()
        def find(atom):
            return next(i for i,line in enumerate(rows) if line[17:20].strip()==CODE and line[12:16].strip()==atom)
        i=find("C1'");line=rows[i]
        if defect=="wrong_element":rows[i]=line[:76]+" O"
        elif defect=="partial_site":rows.pop(i)
        elif defect=="unoccupied":rows[i]=line[:54]+"  0.00"+line[60:]
        elif defect=="undeclared_instance":rows.insert(-1,line[:22]+"   7"+line[26:])
        elif defect=="flat_sugar":
            # Three signed heavy neighbours still point to the original side.
            centers=[rows[find(n)] for n in ("O4'","C2'","N9")]
            coord=[sum(float(row[a:b]) for row in centers)/3 for a,b in ((30,38),(38,46),(46,54))]
            old=[float(line[a:b]) for a,b in ((30,38),(38,46),(46,54))]
            close=[.99*t+.01*o for t,o in zip(coord,old)]
            rows[i]=line[:30]+"".join(f"{v:8.3f}" for v in close)+line[54:]
        model.write_text("\n".join(rows)+"\n")
    with pytest.raises(ValueError):
        prepare_internal_phosphorothioate_sites(*args,**opts)
    assert not args[-1].exists()


def test_two_instances_share_the_definition_and_keep_independent_signs(tmp_path):
    args, opts = case(tmp_path)
    initial = args[2].read_text().splitlines()[:-1]
    second = []
    for i, line in enumerate(initial, len(initial)+1):
        moved_x = float(line[30:38])+25
        second.append(line[:6]+f"{i:5d}"+line[11:22]+f"{int(line[22:26])+10:4d}"+
                      line[26:30]+f"{moved_x:8.3f}"+line[38:])
    args[2].write_text("\n".join([*initial,*second,"END",""]))
    hand = opts["hands"]["D:4"]
    opts["hands"]["D:14"] = hand
    opts["contexts"].append(dict(site="D:14",five_prime_state="linked",three_prime_state="linked",
                                 incoming_site="D:13",outgoing_site="D:15"))
    sign = 1 if hand=="positive" else -1
    opts["link_inputs"].extend([linkage(tmp_path,13,"DG",CODE,"SECOND_IN",retained="OP1",sulfur="S2P",sign=sign),
                                linkage(tmp_path,14,CODE,"DT","SECOND_OUT")])
    result = prepare_internal_phosphorothioate_sites(*args,**opts)
    assert {s["site"] for s in result["sites"]} == {"D:4","D:14"}
    assert (args[-1]/"projected_D_4.cif").read_bytes()==(args[-1]/"projected_D_14.cif").read_bytes()
    assert len(result["link_requests"]["inputs"])==4


def test_a_permuted_phosphorus_definition_is_compared_in_the_declared_basis(tmp_path):
    args, opts = case(tmp_path)
    cif = opts["link_inputs"][0][0]
    rows = cif.read_text().splitlines()
    i = next(i for i,row in enumerate(rows) if row.endswith((" positiv"," negativ")))
    values = rows[i].split()
    values[6], values[8] = values[8], values[6]
    values[-1] = "negativ" if values[-1]=="positiv" else "positiv"
    rows[i] = " ".join(values)
    cif.write_text("\n".join(rows)+"\n")
    result = prepare_internal_phosphorothioate_sites(*args,**opts)
    assert result["sites"][0]["site_geometry"]["phosphorus"]["declared_hand"] == opts["hands"]["D:4"]


@pytest.mark.parametrize("site,atom,field",[(3,"O3'","element"),(3,"C3'","element"),
                                           (5,"OP1","occupancy"),(5,"O5'","occupancy")])
def test_partner_identity_and_occupancy_even_if_outgoing_source_requests_bond_only(tmp_path,site,atom,field):
    args, opts = case(tmp_path)
    rows = args[2].read_text().splitlines()
    i = next(i for i,line in enumerate(rows) if line[:6]=="ATOM  " and int(line[22:26])==site and line[12:16].strip()==atom)
    line = rows[i]
    rows[i] = line[:76]+" N" if field=="element" else line[:54]+"  0.00"+line[60:]
    args[2].write_text("\n".join(rows)+"\n")
    with pytest.raises(ValueError):
        prepare_internal_phosphorothioate_sites(*args,**opts)
    assert not args[-1].exists()
