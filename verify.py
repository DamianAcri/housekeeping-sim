"""Recompute the vertical impulse balance and count the published outcomes."""

import csv
from math import fsum, isfinite
from pathlib import Path

HERE = Path(__file__).resolve().parent
HZ = 600
MASS_KG = 0.036000002175569534
GRAVITY = 9.81


def read(name):
    with (HERE / name).open(newline="", encoding="utf-8") as stream:
        return list(csv.DictReader(stream))


def impulse(rows):
    if [int(row["step"]) for row in rows] != list(range(839, 991)):
        raise ValueError("Expected consecutive samples from step 839 through 990")
    if any(float(row["support"]) or float(row["obstacle_z_N"]) for row in rows):
        raise ValueError("An external support would change the momentum balance")

    z = [float(row["com_z_m"]) for row in rows]
    force = [float(row["jaw_z_N"]) for row in rows]
    if not all(map(isfinite, z + force)):
        raise ValueError("Non-finite measurement")

    # Backward differences estimate velocities at steps 840 and 990.
    v_start = (z[1] - z[0]) * HZ
    v_end = (z[-1] - z[-2]) * HZ
    # Each load is recorded at the end of its integration interval.
    weight_impulse = MASS_KG * GRAVITY * (len(rows) - 2) / HZ
    required = MASS_KG * (v_end - v_start) + weight_impulse
    measured = fsum(force[2:]) / HZ
    return required, measured, abs(measured - required) / weight_impulse


def lost_grasps(rows):
    """Match by experimental setting, since the fine study is a subset."""
    coarse = {r["case"]: r for r in rows if r["study"] == "coarse"}
    lost = []
    for fine in rows:
        if fine["study"] != "fine":
            continue
        case = fine["case"]
        if case not in coarse:
            raise ValueError(f"No coarse match for case {case}")
        for sample in (coarse[case], fine):
            if (
                sample["execution"] != "completed"
                or sample["geometry_ok"] != "True"
                or sample["grasp"] not in ("True", "False")
            ):
                raise ValueError(f"Unscored grasp in pair {case}")
        if coarse[case]["grasp"] == "True" and fine["grasp"] == "False":
            lost.append(case)
    return lost


def main():
    rows = read("cases.csv")
    for study, count in (("room", 6), ("check", 4), ("coarse", 18), ("fine", 7)):
        cases = [row for row in rows if row["study"] == study]
        if len(cases) != count or len({row["case"] for row in cases}) != count:
            raise ValueError(f"Missing or duplicate cases in {study}")
        passed = sum(row["task"] == "True" for row in cases)
        completed = sum(row["execution"] == "completed" for row in cases)
        print(f"{study:6}  {completed:2}/{count} completed    {passed:2}/{count} passed the task")

    lost = lost_grasps(rows)
    print(f"Grasps lost on refinement    {len(lost)}/7    cases {', '.join(lost)}")
    required, measured, error = impulse(read("hold.csv"))
    print(f"Required jaw impulse   {required:.6f} N s")
    print(f"Recorded jaw impulse   {measured:.6f} N s")
    print(f"Mismatch / (mg dt)     {error:.3f}    limit 0.200")
    print("Within tolerance" if error <= 0.2 else "Outside tolerance")


if __name__ == "__main__":
    main()
