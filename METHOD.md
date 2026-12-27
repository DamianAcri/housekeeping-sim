# Experiment notes

## Reading the film

The [45-second film](media/study.mp4) uses saved poses and physical samples. The playback speed varies by shot. The lower progress bar tracks the film. Times beside the experiment labels refer to the simulation.

| Film time | What to look for |
| --- | --- |
| 00–05 s | The gripper closes on the hanging swatch. Orange dots mark loaded contacts. |
| 05–16 s | In room case 2 the base pivots into the doorway and the arm approaches each yellow target. The [full route](media/route.gif) also shows the return. |
| 16–24 s | On a separate bench, the preparation rail disengages. The jaws lift the cloth, hold it and open. The readout shows the combined vertical jaw force at the displayed step. |
| 24–32 s | Two synchronized reference runs differ in mesh spacing. The wire overlay follows the recorded cloth vertices. |
| 32–45 s | The plot accumulates jaw impulse over the last 150 physics steps of the reference hold. |

## What the agents control

The controller runs once per control interval. It receives a timestamped observation and returns a command. The environment checks the command, advances the state and records events. The evaluator reads additional state to decide whether the task succeeded. The camera has no effect on either loop.

| | Room inspection | Cloth bench |
| --- | --- | --- |
| Policy | Geometric search, inverse kinematics and waypoint tracking | Prescribed jaw and wrist motion |
| Observable state | Base pose, four joint angles, jaw gap, blocking geometry | Carriage and jaw positions, gap, material markers, contact count |
| Command | Forward speed, yaw rate, joint targets and jaw gap | Horizontal and vertical offsets and jaw gap |
| Evaluation | Target pose, collision checks and return to start | Lift, slip, bilateral contact, release, mesh integrity and force balance |

Both environments expose an ideal 3 × 3 ray sensor for rigid shapes. It cannot see fabric. The built-in planner has access to the room model. The experiments use scripted policies with no learned perception or reinforcement learning.

## Access and reach

The robot starts in a corridor and turns through the door. For each inspection point, the planner searches for a base position and a valid arm pose. It checks the swept base footprint and conservative arm bounds along the motion. A failed search only rules out the candidates examined. The model omits actuator effort, floor traction and tracking error.

The evaluator checks the tool at control boundaries. The replay stores fewer poses. A frame near a target can therefore miss the instant that satisfied the pose tolerance.

## Sensitivity to mesh spacing

**Hypothesis.** Halving the mesh spacing will preserve the grasp decision for a fixed gripper and motion. The observable is whether the marked region stays raised with pressure on both pads and limited slip after the preparation support comes off.

The coarse study crossed three jaw widths, two lift durations and three triangulations. For refinement I selected the late release, its neighbors differing in one factor and a representative successful case. Matching case numbers in the two groups identify the same settings apart from mesh spacing.

The film shows a separate reference check at both resolutions. I verified that the two saved command streams were byte-for-byte identical and that only the mesh spacing changed in the resolved scenarios. This demonstration is separate from the seven matched comparisons in the table.

| Group | Runs completed | Held | Held and released |
| --- | ---: | ---: | ---: |
| 20 mm mesh | 18 / 18 | 18 | 17 |
| 10 mm mesh, selected pairs | 7 / 7 | 0 | 0 |

All 25 executions passed the recorded geometry checks. All seven matched grasp decisions changed. The single coarse task miss was a late release. Open jaws, a missed approach and zero friction each failed to hold the cloth as expected. These are deterministic sensitivity checks. The counts do not estimate success rates on real fabric.

## Vertical impulse

The reference run has no obstacle reaction or preparation support in the measurement window. With positive Z up, I tested whether the two estimates of jaw impulse differed by at most 20% of the gravitational impulse. This sets the tolerance using the known weight and elapsed time.

The measured mass is approximately 0.036 kg. Over 0.25 s the weight contributes 0.08829 N·s downward. The change in vertical momentum is about +0.00382 N·s. The jaws therefore need to supply approximately 0.09211 N·s upward.

```text
required = mass × (v_end − v_start) + mass × 9.81 × duration
recorded = sum(vertical jaw force) / 600
error    = abs(recorded − required) / (mass × 9.81 × duration)
```

[hold.csv](hold.csv) contains the vertical center of mass position in metres, combined upward jaw load in newtons, support flag and obstacle load. Backward differences of positions at steps 839–840 and 989–990 estimate the two velocities. The 150 loads at steps 841 through 990 cover the interval from 1.40 s to 1.65 s. Including step 840 in the sum would count an extra interval.

The normalized mismatch is 9.383 against a limit of 0.200. The factor of 9.99 in the film is a different quantity, recorded impulse divided by required impulse. The separate static force test was unscored because acceleration exceeded its limit. The calculation identifies an inconsistency without isolating its cause.

## Data scope

[cases.csv](cases.csv) contains 35 selected records from one archived experiment version using seed 7. The room runs used CPU geometry. The cloth runs used Newton 1.9.0 on CUDA. The reference check shares its configuration with coarse case 7. Treat the two groups separately.

- `execution` records whether the run finished. `task` records the task decision. A completed run can miss the task.
- `targets` counts inspection points reached. `returned` records the return to the start pose.
- `geometry_ok` covers the bench geometry and capacity checks. It does not certify force accuracy.
- `release` records the end condition alone. A cloth that was never held can still fall clear.
- `impulse_ok` records the momentum comparison. Blank fields are unavailable or inapplicable.

The CSV lets readers recount the selected outcomes. Only the reference impulse has the underlying physical samples here. The GIF and screenshots were rendered from saved states with a later version of the desktop viewer. Integrating the same commands again on CUDA can give different trajectories, even with a fixed seed.
