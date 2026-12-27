# Housekeeping Sim

I built a mobile manipulation simulator to study two problems in hotel rooms. Can a robot reach both inspection points beside a bed? And when a gripper lifts a piece of cloth, do the simulated forces actually explain the motion?

**[45-second demo (MP4)](https://github.com/DamianAcri/housekeeping-sim/raw/refs/heads/main/media/study.mp4)** · [Experimental method](METHOD.md) · [Run the analysis](#reproduce-the-analysis)

[![Synchronized simulation of two cloth meshes under identical commands. The 20 mm mesh rises with the gripper while the 10 mm mesh slips out.](media/mesh.gif)](media/study.mp4)

*Both simulations use the same jaw and wrist commands, swatch dimensions and material parameters. Only the mesh spacing changes. On the right, the cloth slips through the jaws as the lift starts.*

## When a successful grasp is misleading

I used Newton’s vertex block descent solver on CUDA for the cloth and gripper. I wrote a Python controller interface and a recorder that keeps the physics samples separate from the frames shown in the viewer. That distinction matters when a force spike lasts less than a frame.

In the reference run, the gripper lifted a 36 g swatch, held it and released it on schedule. I ran two checks to decide whether I could trust the model for gripper selection.

**Mesh sensitivity.** I varied jaw width, lift duration and triangle orientation across 18 runs. All 18 held the cloth and 17 released it on time. I selected seven settings for a finer mesh, including the late release. **All seven lost the grasp** when I halved the mesh spacing. The three negative controls also failed to hold, as expected.

**Momentum balance.** I integrated the vertical jaw forces over the last 0.25 s of the reference hold. Then I estimated the impulse needed to account for the swatch’s change in velocity and its weight. The reported forces implied almost ten times that impulse.

![Cumulative jaw impulse over 150 physics steps. Recorded forces give 0.921 N·s. Motion and weight imply 0.092 N·s.](media/impulse.png)

That discrepancy changes what I would use this model for. It helps locate contact failures and test sensitivity. I would need agreement across mesh resolutions and an independent physical measurement before choosing a gripper or sizing an actuator.

## Can the robot reach the bed?

The room experiment uses a mobile base and a four-joint arm. I combined a search over base poses with inverse kinematics and collision checks along each movement. The yellow markers are inspection targets. The arm stops above the bed. The cloth experiment runs on a separate bench.

![The desktop viewer shows a close approach to the first target, joint angles and the event timeline.](media/inspection.png)

**Four of six layouts** allowed both inspections and a return to the corridor. In one layout the entry turn swept the base into a wall. In another the robot reached the first target but the planner found no valid approach to the second. A larger search might find a different route.

[Full route replay](media/route.gif) · [Cloth bench and contact readout](media/swatch.png)

## Reproduce the analysis

Download the [research sample](https://github.com/DamianAcri/housekeeping-sim/archive/refs/heads/main.zip), extract it and run this command in the extracted directory with Python 3.12. It uses only the standard library.

```sh
python verify.py
```

The script matches the seven pairs in [cases.csv](cases.csv) and recalculates both impulses from [hold.csv](hold.csv). The expected verdict is `Outside tolerance`. See [the method](METHOD.md) for the observation and action interfaces, sample selection, units and limitations.

This reproduces the analysis of saved samples. In a separate live CUDA repeatability check, the same commands produced a 2.31 mm difference in slip, above the 1 mm tolerance. The film uses the archived states throughout.

Housekeeping Sim is part of a private robotics R&D project. This repository shares selected simulation results and the code to check them. The simulator, controllers and design files remain private. All footage comes from simulated states.
