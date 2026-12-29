# Housekeeping Sim

I grew up in Mallorca, where a lot of people work in hotels. A friend and I
started wondering how a robot could help the housekeeping staff change beds
between guests. One task I'd like it to handle is pulling off the top sheet
without taking the fitted sheet with it.

I built a simulator to try two simpler things first. Can the robot reach the bed
in a furnished room? Can a gripper pick up a piece of fabric and let go when
it should?

[Watch the 45-second replay](media/study.mp4) · [Download MP4](https://github.com/DamianAcri/housekeeping-sim/raw/refs/heads/main/media/study.mp4) · [Run the force check](#try-it-with-the-recorded-data)

[![Mobile manipulator approaching the first inspection point beside the bed. The graph shows four joint angles.](media/inspection.png)](media/study.mp4)

## Why I don't trust the grasp yet

At first, **17 of 18** gripper settings passed the lift and release test.
The other one held on too long. I picked seven settings to try again, including
the one that released late.

The simulator represents the cloth as a mesh of triangles. I reduced the
spacing between points from 20 mm to 10 mm and kept the gripper settings
the same. **All seven lost their grip.**

![Two reference simulations with identical commands. The cloth on the finer mesh slips through the jaws.](media/mesh.gif)

*In this separate side-by-side replay, both grippers follow exactly the same
commands. Watch the fabric slip through the jaws on the finer mesh.*

I also checked whether the force on the cloth could explain how it moved.
Over a quarter of a second, the recorded force gave about **ten times**
the upward impulse needed to account for the cloth's motion and weight.
Until I understand why, I wouldn't use these runs to choose a physical gripper.

![Cumulative vertical impulse from recorded forces and from motion and weight over 150 physics steps.](media/impulse.png)

## Try it with the recorded data

[Download the files](https://github.com/DamianAcri/housekeeping-sim/archive/refs/heads/main.zip),
unzip them and run these commands from the project folder with Python 3.12.
Both scripts use only the standard library.

```sh
python replay_hold.py
python verify.py
```

[replay_hold.py](replay_hold.py) estimates the cloth's vertical velocity two
ways. One uses the change in height between frames. The other starts at the same
velocity and applies the recorded force and gravity every 1/600 of a second.

After 250 ms, the positions show the cloth moving down at **0.014 m/s**.
The forces predict it would be moving up at **23 m/s**. This tells me the two
records disagree. It doesn't tell me which part of the simulation caused it.

[verify.py](verify.py) checks the 35 archived cases, matches the seven pairs
and calculates the impulse from [hold.csv](hold.csv). The expected result is
`Outside tolerance`.

## Getting to the bed

In a separate test, the robot had to enter the room, reach two points above
the bed and return to the corridor. It managed that in **four of six layouts**.
In one it hit a wall on the way in. In another the planner couldn't find a
position from which the arm could reach the second point.

[Watch the route](media/route.gif) · [How the controller works](METHOD.md#what-the-agents-control) · [Experiment notes](METHOD.md)

This is a public sample from a startup project. The scripts use recorded
simulation data. The simulator, controllers and robot design remain private.
