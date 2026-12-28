# ZXR02 • Autonomous Blind Survey Rover

[![Live Simulation](https://img.shields.io/badge/Live%20Simulation-zx02--rover.web.app-74efc4?style=for-the-badge&logo=firebase&logoColor=102820)](https://zx02-rover.web.app)

> **Launch the interactive 3D simulation directly in your browser:** **[https://zx02-rover.web.app](https://zx02-rover.web.app)**

ZXR02 is an autonomous survey rover simulation with a tethered scout drone, A* dynamic replanning, synthetic 11-nearest-neighbor anomaly classification, articulated arm core pickup, and a real-time Three.js WebGL + 2D tactical field console.

![ZXR02 Rover](rover.png)

---

## Live Simulation

- **Interactive Web Console:** [https://zx02-rover.web.app](https://zx02-rover.web.app)
- No installation or account required — runs the full deterministic survey simulation in the browser with camera modes (`Director camera`, `Overhead survey`, `Rover view`, `Entire field`) and JSON telemetry export.

---

## Repository Layout

| Path | Purpose |
| --- | --- |
| `README.md` | Project overview, launch instructions, architecture, and benchmark results |
| `index.html`, `scene.js` | Local Python console interface and Three.js viewer |
| `public/` | Firebase Hosting web application |
| `*.py` | Survey mission, console server, replay, deployment, and telemetry tooling |
| `native/` | Cyberwave integration and asset-upload documentation |
| `vendor/` | Pinned local Three.js browser modules |
| `*.glb` | Rover, field, drone, arm, and sample 3D models |
| `*.mp4`, `*.png`, `*.jpg` | Demo media and repository assets |

Run the **[live simulation](https://zx02-rover.web.app)** for the browser-only experience. Use the local commands below for source development and benchmarking.

---

## Architecture

```mermaid
flowchart LR
    subgraph Web["Hosted Web Simulation (Firebase Hosting)"]
        UI["public/index.html<br/>2D Map & Mission Console"]
        SIM["public/sim.js<br/>Deterministic Survey Engine"]
        GL["public/scene.js<br/>Three.js WebGL + GLB Models"]
        FB["public/firebase.js<br/>Firebase Analytics (Config Gitignored)"]
        UI <--> SIM
        SIM --> GL
        UI --> FB
    end

    subgraph Local["Local Python Console"]
        CON["console.py<br/>HTTP Server :8732"]
        OPS["operations.py<br/>Survey + Drone + Arm"]
        MIS["mission.py<br/>Grid, A*, 11-NN Classifier"]
        CON --> OPS --> MIS
    end

    subgraph Cloud["Optional Cyberwave Playground"]
        UP["uplink.py<br/>MQTT Pose Echo"]
        ES["editor_sync.py<br/>Twin Sync"]
        UP -.-> ES
    end

    subgraph Replay["Blender Replay Pipeline"]
        MOV["movie.py<br/>Blender 4.4"]
        CUT["cut.py<br/>Pillow + FFmpeg"]
        MOV --> CUT
    end

    OPS -.-> UP
    CON -.-> MOV
```

---

## Mission State Machine

```mermaid
stateDiagram-v2
    [*] --> Drive
    Drive --> Launch : Unscouted rockfall trigger
    Launch --> AerialSurvey : Tether alt >= 9 m
    AerialSurvey --> ReelIn : 6-tick scan complete (radius 6 cells)
    ReelIn --> Drive : Tether alt == 0 m

    Drive --> LowerArm : At Site 01 & no core held
    LowerArm --> Acquire : Arm lowered (arm == 1)
    Acquire --> LiftSample : Core distance <= 0.38 m
    Acquire --> Missed : Core distance > 0.38 m
    LiftSample --> Drive : Arm stowed (arm == 0)

    Drive --> Complete : At Home & all 4 sites inspected
    Drive --> Stopped : No valid route or >250 steps
    Complete --> [*]
    Missed --> [*]
    Stopped --> [*]
```

---

## Autonomous Survey & Replanning Loop

```mermaid
flowchart TD
    A["Depart Home (2, 7)"] --> B["4 Range Beams (40 m / 4 cells)"]
    B --> C{"Rockfall Trigger?"}
    C -- Yes --> D["Launch Tethered Drone (9 m)"]
    D --> E["Map Obstacles within 6 Cells"]
    E --> F["Reel In Tether & Update Known Map"]
    F --> G["A* Replan Around Known Obstacles"]
    C -- No --> H{"At Unvisited Site?"}
    H -- Yes --> I["Collect 2-5 Synthetic Readings"]
    I --> J["11-NN Vote Classifier"]
    J --> K{"Site 01 & No Core?"}
    K -- Yes --> L["Lower Arm -> Acquire Core -> Lift"]
    L --> G
    K -- No --> G
    H -- No --> G
    G --> M{"All 4 Sites Done & Home?"}
    M -- No --> B
    M -- Yes --> N["Mission Complete & Sample Delivered"]
```

---

## Telemetry & Render Sequence

```mermaid
sequenceDiagram
    participant U as User Console
    participant E as Survey Engine (sim.js / operations.py)
    participant P as A* Pilot & 11-NN Classifier
    participant V as 3D Viewer (scene.js)

    U->>E: Start mission
    loop Every simulation tick
        E->>P: Observe range beams / drone scan
        P-->>E: Updated route & replan count
        E->>E: Update rover, drone, tether, arm & core poses
        E-->>V: State snapshot (poses, path, reports)
        V-->>U: Render WebGL frame + 2D tactical map
    end
    U->>E: Export telemetry
    E-->>U: Download survey.json
```

---

## Benchmark Summary

| Metric | Python (`operations.py`) | Browser JS (`public/sim.js`) |
| --- | :---: | :---: |
| Deterministic Trials | 100 | 100 |
| Completed Missions | 100 / 100 | 100 / 100 |
| Core Samples Returned | 100 / 100 | 100 / 100 |
| 11-NN Label Accuracy | 376 / 400 (94.0%) | 375 / 400 (93.8%) |
| Seed 42 Distance / Replans | 840 m / 11 replans | 740 m / 7 replans |
| Seed 42 Drone-Mapped Obstacles | 13 | 15 |

*(Differences in seed 42 arise from Python's Mersenne Twister vs. JavaScript's Mulberry32 PRNG.)*

---

## Quick Start

### 1. Local Python Console (No Account Required)
Requires **Python 3.11+** and a WebGL browser.

```bash
python console.py
```

Open `http://127.0.0.1:8732` and click **Start mission**.

Run the 100 deterministic trials:

```bash
python operations.py
```

### 2. Cyberwave Playground Mode (Optional)
Install `cyberwave==0.7.8` and provide your own key via environment variable (never commit keys or `.scene.json`):

```bash
set CYBERWAVE_API_KEY=your_api_key_here
python deploy.py        # Run once to create private assets and .scene.json
python console.py --cloud
```

Run `python uplink.py` separately to record a new `survey.jsonl`. Do not run two controllers together.

### 3. Firebase Hosting Deploy
Firebase credentials are kept out of this repository via `.gitignore`.

```bash
npm install
cp public/firebase.config.example.js public/firebase.config.js
# Fill in your Firebase project values in public/firebase.config.js
firebase deploy --only hosting
```

### 4. Blender Replay (Optional)
Use **Blender 4.4** with `movie.py`, then run `python cut.py` (requires Pillow and FFmpeg) to regenerate the captioned replay.

---

## Security & Simulation Scope

- **No secrets committed:** API keys, `.env*`, `.scene.json`, DPAPI tokens (`token.bin`, `*.dpapi`), and `public/firebase.config.js` are excluded via `.gitignore`.
- **Simulation disclaimer:** Uses discrete grid cells, 4 range beams, A* planning, and a synthetic 11-neighbor classifier. The tethered drone observes occupancy within 6 cells, pickup uses a proximity check with kinematic attachment, and MQTT position echoes verify transport only. No physical contact physics, image recognition, cable dynamics, or real hardware control is performed.
