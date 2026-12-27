# Housekeeping Sim

Can a mobile manipulator reach two inspection points along the side of a bed? If a simulated gripper lifts a piece of fabric, how much can we trust the contact forces?

I built two experiments to answer those questions. A kinematic model checks access and reach in a hotel room. A separate Newton VBD simulation tests a parallel-jaw gripper on a cloth swatch. All results here come from simulation.

![Accelerated replay of the mobile base entering the room, inspecting two targets and returning to the corridor](media/route.gif)

*Room case 2. The orange line follows the base. Yellow markers identify the two inspection targets. The replay compresses 27.96 s into about eight seconds.*

## Room access

Four of six layouts allowed the robot to reach both targets and return. In one layout the base swept into the corridor wall during the entry turn. In another the robot reached the first target, failed to find a valid approach to the second and returned home.

![Desktop replay at 11.25 seconds with the arm approaching the first target and joint angles visible](media/inspection.png)

*The viewer shows a sampled pose at 11.25 s. The task verdict covers the whole run. The arm is kinematic and the bed covering is scenery.*

## A grasp that failed a physics check

The reference swatch rose at least 61.8 mm during the scored hold, slipped 11.5 mm and dropped after the jaws opened. By the task criteria, it passed.

The reported jaw forces imply **0.921 N·s** of upward impulse over the last 0.25 s of the hold. The motion of the cloth and its weight account for **0.092 N·s**. That gap rules out using these forces to size an actuator. Mesh refinement also reversed the grasp outcome in all seven selected pairs.

![Recorded cloth held between two jaws with orange contact points, material markers and the event timeline](media/swatch.png)

*The 36 g swatch at 1.50 s. The displayed force is one sample. The impulse check uses every physics step in the measurement window.*

## Check the result

Run the following command from this directory with Python 3.12. It uses only the standard library and runs offline.

```sh
python verify.py
```

The script counts the outcomes in [cases.csv](cases.csv) and recomputes the impulse balance from [hold.csv](hold.csv). The expected result is `Outside tolerance`. The [experiment notes](METHOD.md) explain the agents, controls, sample selection and limits.

This repository contains the analysis and selected recordings. The simulator, controller implementations, design parameters and command histories remain private. Physical hardware and an integrated arm–cloth trial are outside the scope of these results.
