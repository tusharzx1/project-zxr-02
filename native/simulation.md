---
agent:
  instructions: Use this search API to find relevant content across this site with keywords or natural-language queries, instead of crawling individual pages. Results are returned in Markdown.
  endpoint: https://docs.cyberwave.com/.well-known/search?q={query}
  method: GET
  documentation: https://developers.cloudflare.com/ai-search/how-to/search-for-agents/
---

> ## Documentation Index
> Fetch the complete documentation index at: https://docs.cyberwave.com/llms.txt
> Use this file to discover all available pages before exploring further.

# Simulation

> Iterate at the speed of code: run any environment in the browser, in MuJoCo, or (soon) Isaac Sim with zero extra setup

Cyberwave turns every [environment](https://docs.cyberwave.com/overview/features/environment.md) into a runnable simulation. Hit **Simulate** in the editor, or flip the SDK into sim mode: same scene, same twins, same code:

```python theme={null}
from cyberwave import Cyberwave

cw = Cyberwave()
robot = cw.twin("the-robot-studio/so101")   # create the twin first: it selects the environment
cw.affect("playground")                     # free; "simulation" starts a billable MuJoCo run

robot.joints.set("shoulder_pan", 45, degrees=True)   # runs against the virtual twin
```

When you're done, `cw.affect("live")` points the same code at the real robot. No rewrites, no second SDK, no second environment.

***

## Why simulate?

> [card] Develop at code speed
>
> Tweak a policy, re-run, see the result in the viewport: no robot, no lab, no waiting on hardware.

> [card] CI for robotics
>
> Run the same scene headlessly in CI. Catch regressions in motion planners, perception, and controllers before they ship.

> [card] Train models
>
> Use simulation rollouts to train and evaluate [VLAs and RL policies](https://docs.cyberwave.com/feature-reference/ml-models.md) on the same twins you'll deploy on.

> [card] Synthetic data
>
> Render camera streams, depth, and joint states from any environment to bootstrap datasets when real-world data is scarce.

***

## Simulation engine agnostic

Set up your environment **once**. Cyberwave handles the export to each backend so you can pick the right tool for the job without re-modeling anything.

> [card] Playground
>
> Browser-based, runs on your machine's compute. Best for fast iteration.

> [card] MuJoCo
>
> High-fidelity, contact-rich physics. Best for RL, evaluation, and reproducible sim sweeps.

> [card] Isaac Sim
>
> GPU-accelerated photoreal simulation. **Coming soon.**

Each twin advertises which backends it supports; see [Simulator compatibility](https://docs.cyberwave.com/feature-reference/catalog/simulation-support.md) to control which simulators an asset or twin can participate in.

***

## Powered by the twin catalog

There's no separate "simulation setup" step. Physics, kinematics, sensors, and collision geometry are read straight from the [digital twins](https://docs.cyberwave.com/overview/features/digital-twin.md) you dropped into the environment; every twin in the [catalog](https://docs.cyberwave.com/feature-reference/catalog.md) ships with a URDF and inertial data ready to simulate.

Add a twin → it's instantly simulatable. Swap a SO-101 for a UR7e → the physics update on the next run.

***

## The two simulators today

Open any environment in the editor and click **Simulate** in the top bar.

### Playground: instant browser physics

[Playground](https://docs.cyberwave.com/feature-reference/environment-editor.md#simulate-tab-playground-physics) is a lightweight rigid-body simulator that runs entirely in your browser, using your machine's compute. There's nothing to install and nothing to wait for; it's running the moment the page loads.

#### Run an existing SO-101 Python script

1. Open the Cyberwave environment that contains your SO-101 twin. Click **Simulate**, open **Simulation setup**, select **Playground**, and turn on **Enable Physics**. Keep the tab open while your script runs.
2. Run [`cyberwave environment list --json`](https://docs.cyberwave.com/overview/tools/cli#cyberwave-environment) and copy the UUID of the environment you opened. In the [Get Environment Twins API reference](https://docs.cyberwave.com/api-reference/rest/DefaultApi.md#src_app_api_environments_get_environment_twins), use that UUID as the path parameter and copy the `uuid` of the SO-101 from the response. Use the twin's UUID in the script below.
3. On the machine where you run your script, install the Cyberwave SDK with `python -m pip install cyberwave` and [set `CYBERWAVE_API_KEY`](https://docs.cyberwave.com/overview/tools/python-sdk#authentication). Run this check before adapting your existing motion code.

```python theme={null}
from math import degrees
from time import monotonic, sleep

from cyberwave import Cyberwave

cw = Cyberwave()
arm = cw.twin(twin_id="YOUR_SO101_TWIN_UUID")
cw.affect("playground")

joint = "shoulder_pan"
target = 10
arm.joints.set(joint, target, degrees=True)

deadline = monotonic() + 10
while monotonic() < deadline:
    position = arm.joints.get(what_joints=[joint]).get(joint)
    if position is not None and abs(degrees(position) - target) <= 2:
        print(f"{joint}: {degrees(position):.1f} degrees")
        break
    sleep(0.25)
else:
    raise TimeoutError("The reported joint position did not reach the target.")
```

If the joint already sits near 10 degrees, try a different target within its
limits. In **Simulate**, check that the shoulder moves and that the script
reports a position within two degrees of the target. Joint readings are in
radians, so the script converts them to degrees.

If the command times out, check that the UUID belongs to the twin visible in the
open **Simulate** tab and that **Enable Physics** is on. For a blank viewport or
a MuJoCo startup failure, see [simulation troubleshooting](https://docs.cyberwave.com/support/troubleshooting.md#simulation-and-runtime-mode).

If your script reads camera frames through the SDK or depends on contact-rich physics, use [MuJoCo](#mujoco-contact-rich-physics-your-way). To run on a physical SO-101, first follow the [hardware setup guide](https://docs.cyberwave.com/tutorials/so101-teleop-dataset.md#step-2-pair-the-hardware), pair the arm with its twin, and verify the connection in **Live** before sending commands from the script.

**Locomotion previews in Playground too.** Locomotion and flight commands drive
the twin in the browser viewport exactly like the keyboard teleop overlay does,
so you can sanity-check a driving/flying script before pointing it at hardware:

```python theme={null}
dog = cw.twin("unitree/go2")
dog.move_forward()               # the GO2 walks forward in the viewport
dog.turn_left()

drone = cw.twin("dji/tello")
drone.commands.takeoff()         # rises to its hover altitude
drone.move_forward()
drone.commands.land()
```

**Camera previews, including depth.** Each camera on a twin gets its own tile in
the right sidebar, previewing what that camera sees as you move things around. A
depth camera previews as the same grayscale ramp it produces in MuJoCo — near
surfaces dark, far ones bright, scaled to the sensor's own range, with anything
past its reach left white. Playground previews are for framing and reach; to pull
frames into code or a workflow, run the environment in MuJoCo.

### MuJoCo: contact-rich physics, your way

Need real grasps, friction, and reproducible RL sweeps? Cyberwave one-click-exports any environment to MuJoCo, two ways:

> [card] Export and run anywhere
>
> Download a self-contained MuJoCo scene (XML + meshes) and run it on your laptop, your cluster, or your CI runner. Backed by the [environment MuJoCo export API](https://docs.cyberwave.com/api-reference/rest/DefaultApi.md).

> [card] Run in the Cyberwave cloud
>
> Kick off a MuJoCo simulation from the editor and stream results straight back into the browser viewport, no local install required.

All twins in the environment must be marked MuJoCo-compatible before a remote run starts; [see how the compatibility gate works](https://docs.cyberwave.com/feature-reference/catalog/simulation-support.md).

### Camera playback statistics

Simulation camera panels show **video fps**. Hover or focus this value for its
meaning: it counts received or decoded video frames, which can repeat an older
image. It does not measure fresh camera observations or prove real-time control.

### One simulation per environment

An environment runs one cloud simulation at a time. Starting a new one stops
whatever was still running first, so pressing **Simulate** again always gives you
a clean run rather than two robots fighting over the same twin.

If a second start arrives while one is already in flight — a second browser tab,
a teammate, or an SDK call racing the editor — the API returns `409` naming the
simulation that already holds the environment.

***

## Speaker and microphone audio in MuJoCo

Speaker and microphone twins work in MuJoCo simulations too. Upload a WAV file
as a speaker twin's audio source in the editor (optionally looping it), start
the simulation, and any microphone twin in the same environment hears it —
useful for testing audio-based perception (wake words, sound classification)
without a physical room.

A speaker that's actively playing shows a small wave animation expanding
forward from it in the 3D viewport, so you can tell it's emitting audio at a
glance without opening any panel.

The audio format — sample rate, channels, and bit depth — is set per sensor
under **Sensor Parameters** in the asset editor, for microphones and speakers
alike. Leave a field blank and it falls back to 48000 Hz, 16-bit, with the
channel count taken from the sensor type: `audio_stereo` is 2 channels and every
other microphone type is 1. A speaker falls back to 2, so set channels to `1`
for a mono source such as a single warning speaker.

***

## Mapping and autonomous navigation in simulation

Mobile twins can build an occupancy map during a MuJoCo run, exactly as they do
on hardware. Start the simulation, press **Start Mapping**, drive the robot
around the environment, then press **Stop Mapping**: the map streams into the
viewport while you drive and is saved to the twin when you stop.

Once a map is saved, the twin localizes against it and follows waypoints on its
own — the same **Move Twin** and waypoint workflows you use on a real robot, and
the same navigation stack running behind them. Send a goal and the robot plans a
path, avoids what its lidar sees, and reports progress back to the workflow.

On a real Go2, a printed AprilTag recorded during mapping lets the robot find
itself on the saved map after a restart. See
[AprilTag relocalization](https://docs.cyberwave.com/robots/go2-apriltag-relocalization.md).

Supported today: **Unitree Go2** and **MiR250** (including the Coesia variant).
The MiR250 fuses its front and rear lidars into a single 360° scan, so a single
pass down an aisle maps both sides.

***

## Runtime profiles, cost, and what each serves

`cw.affect(...)` picks the runtime and, for MuJoCo, **starts the simulation for you**:

* `cw.affect("simulation")` / `"sim"` / `"mujoco"` — starts (or reuses) a **MuJoCo** run. A MuJoCo simulation is a billable cloud instance (**\~0.6 credits/hour**); selecting it logs the cost. Pass `environment_id=` / `duration=` to `affect()`, or set `CYBERWAVE_ENVIRONMENT_ID`.
* `cw.affect("playground")` — lightweight kinematic runtime, no MuJoCo instance, no cost.
* `cw.affect("live")` — real hardware.

Stop a run with `sim.stop()` (it also stops at its `duration`):

```python theme={null}
cw = Cyberwave(environment_id="acme/envs/floor")
camera = cw.twin("cyberwave/standard-cam")
cw.affect("simulation")               # starts MuJoCo, logs ~0.6 credits/hour
frame = camera.get_frame()            # reads from the running sim
...
cw.environments.simulations.get_active(camera.environment_id).stop()
```

What each runtime serves:

* **Any sim runtime**: `pose`, `joints`.
* **MuJoCo only**: camera frames, `get_video()`, depth, point clouds, LiDAR — otherwise `SimulationNotRunningError` / `SimulationLevelError`.
* **Any sim runtime**: locomotion and flight control surfaces — `twin.commands.*`, `twin.locomotion.*`, `twin.flight.*` and their twin shortcuts (`twin.move_forward()`, `twin.takeoff()`, `twin.land()`, …). In MuJoCo a drone flies under thrust, so it obeys gravity and contacts
* **Not in simulation**: the `imu` and `gps` sensors — raise `NotSimulatedError` (live/driver-only). A twin positioned from GPS renders from its saved position in Simulate; see [Geo reference](https://docs.cyberwave.com/feature-reference/environment-editor/geo-reference.md).
* **Not available yet**: the `compass` sensor isn't implemented in any runtime.

***

## See simulation in action

> [card] [Autonomous rover inspection](https://docs.cyberwave.com/tutorials/rover-ai-mission.md)
>
> Build and run an AI-driven inspection mission in a fully simulated environment.

> [card] [Train a VLA with SO-101](https://docs.cyberwave.com/tutorials/train-vla-cyberwave.md)
>
> Collect data, train a vision-language-action model, and validate in sim before touching hardware.

> [card] [Go2: digital to physical](https://docs.cyberwave.com/tutorials/go2-digital-to-physical.md)
>
> Configure a Unitree Go2 in simulation, then flip the same code onto the real robot.

> [card] [Sandwich-making robot (SmolVLA)](https://docs.cyberwave.com/tutorials/sandwich-robot-smolvla.md)
>
> Train, evaluate, and iterate a manipulation policy with simulation in the loop.


This documentation is built and hosted on [Mintlify](https://mintlify.com), a developer documentation platform.
