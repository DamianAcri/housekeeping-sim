# Housekeeping Sim

I started this project to explore how a mobile robot could help hotel housekeepers change bed linen between guests. The first experiments look at whether a robot can reach the bed in a furnished room and whether a gripper can lift and release fabric.

I built Housekeeping Sim to test robot controllers and automate experiments in mobile manipulation. A control agent drives the robot through a Python interface. A research agent submits batches of scenarios, reads the results and decides which failures to investigate. Both can run without opening the viewer.

[Watch the 45-second replay](media/study.mp4) · [Download MP4](https://github.com/DamianAcri/housekeeping-sim/raw/refs/heads/main/media/study.mp4) · [Experiment notes](METHOD.md) · [Check the results](#check-the-results)

[![Mobile manipulator approaching the first inspection point beside the bed. The graph shows four joint angles.](media/inspection.png)](media/study.mp4)

## What does the agent do?

In the opening experiment I asked whether feedback from one point on a hanging cloth could keep it at least 50 mm above its reference height for half a second. I gave the controller a 65 mm lift target. It reads the height of the marked point and adjusts the wrist every five physics steps.

At **0.833 s**, the marker was still **26.1 mm below target**. The controller increased the wrist offset from 60.0 to 61.5 mm and kept the jaw target at 2 mm. As the error shrank, so did the corrections.

[![Cloth replay with recorded marker readings, the next wrist command and recorded control channels.](media/swatch.png)](media/study.mp4)

*The blue curve is the commanded wrist offset. The inspector pairs a saved observation with the command that followed it. The two verdicts at the bottom refer to the whole episode.*

The controller made 360 decisions in three simulated seconds. The minimum rise during the scored hold was 62.6 mm and the cloth fell clear on release. The simulated vertical force still failed the static load check. That distinction matters if an agent is selecting a gripper based on the results.

An AI agent can supply its own policy as a Python callable. The example uses a feedback rule and simulator state. It has no trained model or visual perception.

```python
# Inside the private simulator, with a policy supplied by the caller
from housekeeping_sim import Environment

env = Environment("scenarios/cloth_swatch.json")
try:
    obs = env.observe()
    while not obs["done"]:
        action = policy(obs)
        obs = env.step(action)
    result = env.evaluate()
finally:
    env.close()
```

## How does an agent choose the next experiment?

I used a Python script to submit JSON studies through `sweep()`. It reads execution status, task decisions and measurements from each report. A completed simulation can still contain a missed grasp.

In an earlier study, **17 of 18** gripper settings passed the full task. The script selected the late release, its neighbors and one successful example for a second pass. With the mesh spacing halved, **all seven lost the grasp**. The [selection rule and controls](METHOD.md#sensitivity-to-mesh-spacing) explain what those counts mean.

![Two reference simulations with identical commands. The cloth on the finer mesh slips through the jaws.](media/mesh.gif)

*Reference pair with identical motion commands. Both use the same material and dimensions. Only the mesh spacing changes.*

I also checked the reference hold against conservation of momentum. Over 0.25 s the jaw forces implied an upward impulse of **0.921 N·s**. Motion and weight accounted for **0.092 N·s**. I use these experiments to find contact failures. Choosing hardware would require independent measurements and agreement across resolutions.

![Cumulative vertical impulse from recorded forces and from motion and weight over 150 physics steps.](media/impulse.png)

## Can the robot reach both inspection points?

A separate room model tests access. A geometric planner searches for base poses, solves inverse kinematics and checks the motion for collisions. In four of six layouts the robot reached both targets above the bed and returned to the corridor. One entry turn hit a wall. In another layout the search exhausted its candidates for the second approach.

[Full route replay](media/route.gif) · [Sensors, commands and evaluation](METHOD.md#what-the-agents-control)

## Check the results

[Download the research sample](https://github.com/DamianAcri/housekeeping-sim/archive/refs/heads/main.zip), extract it and run the following command with Python 3.12. It uses only the standard library.

```sh
python verify.py
```

The script counts 35 archived cases in [cases.csv](cases.csv), matches the seven pairs and recomputes both impulses from [hold.csv](hold.csv). The expected verdict is `Outside tolerance`. The opening feedback experiment is a separate, later run.

The download contains selected simulation evidence and the analysis script. The simulator, controllers, full recordings and robot design files remain private. All footage shows simulated states. The [experiment notes](METHOD.md) cover the limits of replay and repeatability.
