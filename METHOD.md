# Experiment notes

## Reading the film

The [45-second film](media/study.mp4) replays recorded states. Times in the viewport are simulated seconds. The film changes playback speed and camera framing between shots.

| Film time | Recording | What to look for |
| --- | --- | --- |
| 00–16 s | Marker feedback | The gripper closes, the rail disengages and the wrist climbs. The blue curve flattens near the target and rises again after the jaws open. |
| 16–31 s | Room case 2 | The base turns through the door. The four joint traces show two reaches and retractions before the return. |
| 31–39 s | Reference pair | The two meshes follow identical commands. The wires show recorded triangle edges. |
| 39–45 s | Reference hold | Two estimates of cumulative upward impulse diverge over 150 physics steps. |

## What the agents control

One Python function decides how to move the robot at each step. A separate
script chooses which experiments to repeat after a batch finishes. Both run
without a display. The screenshots come from the desktop replay tool.

[![Cloth replay with recorded marker readings, the next wrist command and recorded control channels.](media/swatch.png)](media/study.mp4)

In the opening shot, the controller tries to raise a marked point on the cloth
by 65 mm. The blue curve shows how far it asks the wrist to move. The plot
pairs each height reading with the next command.

| | Room inspection | Cloth bench |
| --- | --- | --- |
| Controller shown | Geometric search, inverse kinematics and waypoint tracking | Marker feedback in the opening shot, prescribed motion in the reference pair |
| Observable state | Base pose, four joint angles, jaw gap, blocking geometry | Carriage and jaw positions, gap, material markers, candidate contact count |
| Command | Forward speed, yaw rate, joint targets and jaw gap | Horizontal and vertical offsets and jaw gap |
| Evaluation | Target pose, collision checks and return to start | Lift, slip, bilateral contact, release, mesh integrity and force balance |

### One decision

A Python policy receives a time-stamped observation. The environment checks its command, applies it for the control interval and records events. The evaluator has access to additional quantities such as reaction forces. Both environments include an ideal 3 × 3 ray sensor for rigid shapes. It cannot see fabric. The feedback controller reads a material marker directly. The room planner uses a known map.

The opening run used a 600 Hz solver and a 120 Hz policy. At step 500 the observed marker height was 1.4389 m. The goal was 1.4650 m. The command at that boundary set the vertical wrist offset to 0.0615 m for steps 500 through 504. The reading at step 500 precedes the effect of this command.

The control goal was relative to the initial marker height. The evaluator measured lift relative to the instant the rail came off. From 1.15 to 1.65 s, the minimum rise was 62.6 mm against a 50 mm threshold. Accumulated slip was 10.1 mm against a 15 mm limit. Both pads maintained pressure and the release passed. Mean vertical force was 3.36 N against a target of 0.353 N with 20% tolerance.

I checked the saved controller against all 360 recorded decisions using the stored marker heights. This checks the policy and timing for one trajectory. The run is separate from the archived study and excluded from the CSVs.

### Choosing a follow-up

For each group of settings the simulator saves a report. I used a Python
script to check whether the simulation finished, whether the cloth stayed
in the jaws and whether it came free in time. Those are separate checks.
The selection rule below uses these reports to pick the next set of runs.
The controller and the selection script use fixed rules. Neither uses a trained model.

## Access and reach

The robot starts in a corridor and turns through the door. For each inspection point, the planner searches for a base position and a valid arm pose. It checks the swept base footprint and conservative arm bounds along the motion. A failed search only rules out the candidates examined. The model omits actuator effort, floor traction and tracking error.

The evaluator checks the tool at control boundaries. The replay stores fewer poses. A frame near a target can therefore miss the instant that satisfied the pose tolerance.

## Sensitivity to mesh spacing

I wanted to know whether the same gripper motion would still hold the cloth if I halved the mesh spacing. Once the support comes off, the marked area has to stay raised, both pads must keep pressing on the cloth and the cloth must stay within the slip limit.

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

The normalized mismatch is 9.383 against a limit of 0.200. Dividing recorded impulse by required impulse gives a ratio of 9.99. In this archived reference run the static force test was unscored because acceleration exceeded its limit. The calculation identifies an inconsistency without isolating its cause.

### Replaying the force readings

[replay_hold.py](replay_hold.py) uses the same 150 intervals. It treats the
36 g cloth as a single mass moving vertically. Starting with the estimated
velocity at step 840, it adds `(jaw_force / mass - 9.81) / 600` to the velocity
at each step. Every 30 steps it compares the result with the velocity estimated
from the last two positions. This calculation assumes the logged force is the
total upward force from both jaws, in newtons. It cannot reproduce the cloth
shape or the contacts between the fabric and the jaws.

## Data scope

[cases.csv](cases.csv) contains 35 selected records from one archived experiment version using seed 7. The room runs used CPU geometry. The cloth runs used Newton 1.9.0 on CUDA. The reference check shares its configuration with coarse case 7. Treat the two groups separately.

- `execution` records whether the run finished. `task` records the task decision. A completed run can miss the task.
- `targets` counts inspection points reached. `returned` records the return to the start pose.
- `geometry_ok` covers the bench geometry and capacity checks. It does not certify force accuracy.
- `release` records the end condition alone. A cloth that was never held can still fall clear.
- `impulse_ok` records the momentum comparison. Blank fields are unavailable or inapplicable.

The CSV lets readers recount the selected outcomes. Only the reference impulse has the underlying physical samples here. The replay uses a later version of the desktop viewer. Integrating the same commands again on CUDA can give different trajectories, even with a fixed seed.

In a separate live repeatability check, two integrations of the same commands differed by 2.31 mm in slip, above the 1 mm limit. Replaying a trace reads the stored states directly. The download reproduces the selected calculations from those records.
