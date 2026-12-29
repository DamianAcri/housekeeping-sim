"""Compare the vertical motion of a 36 g cloth sample with the recorded forces."""

from verify import GRAVITY, HZ, MASS_KG, impulse, read


def replay(rows):
    # Step 839 gives us the initial velocity at step 840.
    height = [float(row["com_z_m"]) for row in rows]
    velocity = (height[1] - height[0]) * HZ

    for i, row in enumerate(rows[2:], start=2):
        # Apply the recorded upward force and gravity for one time step.
        acceleration = float(row["jaw_z_N"]) / MASS_KG - GRAVITY
        velocity += acceleration / HZ
        observed = (height[i] - height[i - 1]) * HZ
        yield i - 1, observed, velocity


def main():
    rows = read("hold.csv")
    # Also checks the time steps and rules out support from other objects.
    required, recorded, _ = impulse(rows)
    print("Vertical velocity (m/s), positive upwards")
    print("Time (ms)   From positions   From forces")
    for step, observed, predicted in replay(rows):
        if step % 30 == 0:
            print(f"{step * 1000 / HZ:9.0f}   {observed:14.3f}   {predicted:11.3f}")
    print(f"Recorded impulse / required impulse = {recorded / required:.2f}")


if __name__ == "__main__":
    main()
