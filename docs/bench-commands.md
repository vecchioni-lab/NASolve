# Short commands at the bench

## Continue an ordinary refinement

Use these from a NASolve workspace after PostMR. The first line lists the
current checkpoint. Run the second only if that is the parent you want.

```sh
nasolve refine status
nasolve refine continue
```

The two commands use the same options and checks as `nasolve checkpoints list`
and `nasolve autorefine`. The second starts one real refinement round, five
cycles by default. It can create a new numbered result. The active workspace
is a convenience. NASolve does not guess from directory dates or pick the
lowest residual. Use a run path and checkpoint ID or bookmark to be explicit.

```sh
nasolve refine status /path/to/AutoMR/run_001
nasolve refine continue /path/to/AutoMR/run_001 --from refine-001 --cycles 2
```

An isolated register experiment or `solve 899` exercise is not an ordinary
checkpoint. For a paused campaign, choose `nasolve campaign run ROOT` with
the appropriate dataset and stop stage.

## Check an intended sticky end

Give the **written** residue labels in paired order and the crystal operation
on the second strand. Replace these illustrative labels and translation.
This example compares A1 to C2 and A2 to C1 after translating C by one cell
along a. No coordinates move.

```sh
nasolve sticky end check A:1,2 C:2,1 x+1,y,z
```

The model defaults to the current ordinary checkpoint. Choose `--model FILE`
or `--run RUN --from ID` for another input. Use `op=-x,-y,z` when a
symmetry operator begins with a minus sign. The default output directory
`sticky-end` must be fresh. The command prints its longer
`nasolve-topostitch-chi` form. See that program for multiple edges and maps.

## Review a proposed force

With a previously reviewed end-placement packet in a folder called `trial`,
use `nasolve sticky end force trial`. The packet must supply
`model.pdb`, `discovery.json`, `registration.json` and `fit.json`.
Use `--model`, `--current` or `--run RUN --from ID` for a different
location of the **same** verified input. A contact check alone does not
create this packet.

This calls the existing `nasolve-topostitch-fit` reader. It prints the
corresponding command and a JSON proposal. Check the assigned partner,
image, allowed motion, conflict and budget warnings. It never applies
a restraint, writes a new model or selects a checkpoint. For separate
input filenames use `nasolve-topostitch-fit --help`.
