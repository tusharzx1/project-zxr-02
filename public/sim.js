// Client-side port of mission.py + operations.py for standalone Firebase Hosting.
// Uses deterministic Mulberry32 PRNG + Box-Muller Gaussian sampling.

const W = 23;
const H = 15;
const HOME = [2, 7];
const SITES = [[9, 3], [19, 3], [19, 12], [9, 11]];
const STEP = 10;
const DIRS = [[1, 0], [0, 1], [-1, 0], [0, -1]];

const key = (p) => `${p[0]},${p[1]}`;
const same = (a, b) => a[0] === b[0] && a[1] === b[1];
const inside = (p) => p[0] >= 0 && p[0] < W && p[1] >= 0 && p[1] < H;
const manhattan = (a, b) => Math.abs(a[0] - b[0]) + Math.abs(a[1] - b[1]);
const dist3 = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
const xy = (p) => [(p[0] - 11) * STEP, (7 - p[1]) * STEP];
const round3 = (n) => Math.round(n * 1000) / 1000;

function makeRng(seed) {
  let state = seed >>> 0;
  let spare = null;
  const random = () => {
    state = (state + 0x6d2b79f5) >>> 0;
    let t = Math.imul(state ^ (state >>> 15), 1 | state);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
  return {
    random,
    randrange(a, b) {
      return a + Math.floor(random() * (b - a));
    },
    shuffle(arr) {
      for (let i = arr.length - 1; i > 0; i--) {
        const j = Math.floor(random() * (i + 1));
        [arr[i], arr[j]] = [arr[j], arr[i]];
      }
      return arr;
    },
    gauss(mean = 0, sigma = 1) {
      if (spare !== null) {
        const v = spare;
        spare = null;
        return mean + sigma * v;
      }
      let u = 0;
      let v = 0;
      while (u === 0) u = random();
      while (v === 0) v = random();
      const mag = Math.sqrt(-2 * Math.log(u));
      spare = mag * Math.sin(2 * Math.PI * v);
      return mean + sigma * mag * Math.cos(2 * Math.PI * v);
    },
  };
}

function sortedCoords(set) {
  return [...set]
    .map((k) => k.split(",").map(Number))
    .sort((a, b) => a[0] - b[0] || a[1] - b[1]);
}

function buildField(seed) {
  const r = makeRng(seed);
  const walls = new Set();
  for (const x of [6, 14]) {
    for (let y = 0; y < H; y++) {
      if (y !== 1 && y !== 7 && y !== 13) walls.add(key([x, y]));
    }
  }
  for (let x = 10; x < 22; x++) {
    if (x !== 14 && x !== 18) walls.add(key([x, 7]));
  }
  const protectedPts = [...SITES, HOME];
  for (let i = 0; i < 20; i++) {
    const p = [r.randrange(1, W - 1), r.randrange(2, H - 2)];
    if (![5, 6, 7, 13, 14, 15].includes(p[0]) && p[1] !== 7) {
      if (Math.min(...protectedPts.map((q) => manhattan(p, q))) > 1) {
        walls.add(key(p));
      }
    }
  }
  return walls;
}

function plan(start, goal, blocked) {
  const startK = key(start);
  const goalK = key(goal);
  const open = [[0, 0, start]];
  const cost = new Map([[startK, 0]]);
  const parent = new Map();

  while (open.length) {
    let bestIdx = 0;
    for (let i = 1; i < open.length; i++) {
      if (open[i][0] < open[bestIdx][0] || (open[i][0] === open[bestIdx][0] && open[i][1] < open[bestIdx][1])) {
        bestIdx = i;
      }
    }
    const [, g, p] = open.splice(bestIdx, 1)[0];
    const pk = key(p);
    if (g !== cost.get(pk)) continue;
    if (pk === goalK) {
      const route = [];
      let cur = pk;
      while (cur !== startK) {
        route.push(cur.split(",").map(Number));
        cur = parent.get(cur);
      }
      return route.reverse();
    }
    for (const [dx, dy] of DIRS) {
      const v = [p[0] + dx, p[1] + dy];
      const vk = key(v);
      if (inside(v) && !blocked.has(vk) && g + 1 < (cost.get(vk) ?? 1e9)) {
        cost.set(vk, g + 1);
        parent.set(vk, pk);
        open.push([g + 1 + manhattan(v, goal), g + 1, v]);
      }
    }
  }
  return null;
}

const MEANS = [
  [0.28, 0.27, 0.36],
  [0.65, 0.58, 0.5],
];

function sampleSensor(r, label, noise = 0.16) {
  return MEANS[label].map((m) => round3(r.gauss(m, noise)));
}

const trainRng = makeRng(518);
const BANK = Array.from({ length: 240 }, (_, i) => [sampleSensor(trainRng, i % 2), i % 2]);

function classify(v) {
  const nearest = BANK.map(([x, y]) => [dist3(v, x), y])
    .sort((a, b) => a[0] - b[0])
    .slice(0, 11);
  return nearest.reduce((sum, [, y]) => sum + y, 0) / 11;
}

function inspectSite(r, label) {
  const readings = [];
  let score = 0.5;
  for (let i = 0; i < 5; i++) {
    readings.push(sampleSensor(r, label, 0.29));
    const avg = [0, 1, 2].map((c) => readings.reduce((s, row) => s + row[c], 0) / readings.length);
    score = classify(avg);
    if (readings.length >= 2 && Math.abs(score - 0.5) > 0.32) break;
  }
  return {
    vote: round3(score),
    samples: readings.length,
    flag: score >= 0.5,
    readings,
  };
}

class Pilot {
  constructor() {
    this.known = new Set();
    this.goals = SITES.map((s) => [...s]);
    this.route = [];
    this.replans = 0;
  }

  decide(p, observed) {
    for (const k of observed) this.known.add(k);
    this.goals = this.goals.filter((g) => !same(g, p));
    const changed = this.route.some((cell) => this.known.has(key(cell)));
    if (changed) this.replans += 1;
    if (!this.route.length || changed) {
      const targets = this.goals.length ? this.goals : [HOME];
      const paths = targets.map((goal) => plan(p, goal, this.known)).filter(Boolean);
      this.route = paths.reduce((best, cur) => (!best || cur.length < best.length ? cur : best), null) || [];
    }
    return changed;
  }
}

export class Survey {
  constructor(seed = 42, adaptive = true) {
    this.seed = seed;
    this.r = makeRng(seed + 123);
    this.pilot = new Pilot();
    this.walls = buildField(seed);
    this.truth = [0, 0, 1, 1];
    this.r.shuffle(this.truth);
    this.path = [[...HOME]];
    this.p = [...HOME];
    this.reports = [];
    this.event = "Departing base";
    this.status = "running";
    this.boulder = null;
    this.adaptive = adaptive;
    this.heading = -Math.PI / 2;
    this.blockAt = 3 + (seed % 7);
    if (!adaptive) this.pilot.known = new Set(this.walls);

    this.alt = 0;
    this.scan = [];
    this.picked = false;
    this.arm = 0;
    this.phase = "Drive";
    this.counter = 0;
    this.scouted = false;
  }

  block() {
    for (const v of this.pilot.route.slice(1)) {
      const isSpecial = [...SITES, HOME].some((q) => same(q, v));
      if (!isSpecial && !this.walls.has(key(v)) && manhattan(v, this.p) <= 4 && !this.boulder) {
        this.boulder = [...v];
        this.walls.add(key(v));
        return true;
      }
    }
    return false;
  }

  transition(phase) {
    this.phase = phase;
    this.counter = 0;
    this.event = phase;
  }

  stepMission() {
    if (this.status !== "running") return;
    this.event = "";
    if (this.path.length === this.blockAt) this.block();
    const [x, y] = this.p;
    const obs = new Set();
    for (const [dx, dy] of DIRS) {
      for (let i = 1; i <= 4; i++) {
        const q = [x + i * dx, y + i * dy];
        const qk = key(q);
        if (this.walls.has(qk)) {
          obs.add(qk);
          break;
        }
      }
    }
    const siteIdx = SITES.findIndex((s) => same(s, this.p));
    if (siteIdx !== -1 && this.pilot.goals.some((g) => same(g, this.p))) {
      const result = inspectSite(this.r, this.truth[siteIdx]);
      this.reports.push({ site: siteIdx, ...result });
      this.event = `Station ${siteIdx + 1} • ${result.flag ? "anomaly" : "normal"}`;
    }
    if (this.pilot.decide(this.p, this.adaptive ? obs : new Set())) {
      this.event = "Route blocked • new path calculated";
    }
    if (same(this.p, HOME) && !this.pilot.goals.length) {
      this.status = "complete";
      this.event = "All samples returned";
      return;
    }
    if (!this.pilot.route.length || this.path.length > 250) {
      this.status = "stopped";
      return;
    }
    if (
      this.reports.length &&
      same(this.p, SITES[this.reports[this.reports.length - 1].site]) &&
      this.event.startsWith("Station")
    ) {
      return;
    }
    const q = this.pilot.route.shift();
    if (this.walls.has(key(q))) {
      this.status = "blocked";
      return;
    }
    this.heading = Math.atan2(q[1] - y, q[0] - x);
    this.p = [...q];
    this.path.push([...q]);
  }

  step() {
    if (this.status !== "running") return;
    this.event = "";
    this.counter += 1;
    if (this.phase === "Drive") {
      if (!this.scouted && this.path.length >= this.blockAt && this.pilot.route.length) {
        this.block();
        this.transition("Launch");
        return;
      }
      if (same(this.p, SITES[0]) && !this.picked) {
        this.heading = 0;
        this.transition("Lower arm");
        return;
      }
      this.stepMission();
      if (this.status === "complete" && this.picked) {
        this.event = "Sample delivered to base";
      }
    } else if (this.phase === "Launch") {
      this.alt = Math.min(9, this.counter * 0.75);
      if (this.alt >= 9) this.transition("Aerial survey");
    } else if (this.phase === "Aerial survey") {
      if (this.counter === 1) {
        this.scan = sortedCoords(this.walls).filter((q) => Math.hypot(this.p[0] - q[0], this.p[1] - q[1]) <= 6);
        if (this.adaptive) {
          for (const q of this.scan) this.pilot.known.add(key(q));
        }
        this.event = `Drone mapped ${this.scan.length} obstacles`;
      }
      if (this.counter >= 6) this.transition("Reel in");
    } else if (this.phase === "Reel in") {
      this.alt = Math.max(0, 9 - this.counter * 0.75);
      if (this.alt === 0) {
        this.scouted = true;
        this.transition("Drive");
      }
    } else if (this.phase === "Lower arm") {
      this.arm = Math.min(1, this.counter / 12);
      if (this.arm >= 1) this.transition("Acquire");
    } else if (this.phase === "Acquire") {
      if (this.counter === 3) {
        const poses = this.poses();
        if (dist3(poses.grip.slice(0, 3), poses.sample.slice(0, 3)) > 0.38) {
          this.status = "missed";
          return;
        }
        this.picked = true;
        this.event = "Sample retained";
      }
      if (this.counter >= 6) this.transition("Lift sample");
    } else if (this.phase === "Lift sample") {
      this.arm = Math.max(0, 1 - this.counter / 12);
      if (this.arm === 0) this.transition("Drive");
    }
  }

  poses() {
    const [x, y] = xy(this.p);
    const yaw = Math.PI / 2 - this.heading;
    const at = (f, z, roll = 0) => [
      x + Math.cos(this.heading) * f,
      y - Math.sin(this.heading) * f,
      z,
      roll,
      0,
      yaw,
    ];
    const angle = (1 - this.arm) * (Math.PI / 2);
    const forward = 3.29 + 1.98 * Math.sin(angle);
    const height = 2.42 - 1.98 * Math.cos(angle);
    const [s0x, s0y] = xy(SITES[0]);
    const fallPos = this.boulder ? [...xy(this.boulder), 0, 0, 0, 0] : [0, 0, -15, 0, 0, 0];
    return {
      rover: at(0, 0),
      drone: at(-1.14, 2.311 + this.alt),
      wire: at(-1.14, 2.1 + this.alt),
      grip: at(forward, height),
      reach: at(forward, height, -angle),
      sample: this.picked ? at(forward + 0.22, height - 0.28) : [s0x + 3.51, s0y, 0.16, 0, 0, 0],
      fall: fallPos,
    };
  }

  state() {
    return {
      seed: this.seed,
      walls: sortedCoords(this.walls),
      known: sortedCoords(this.pilot.known),
      path: this.path.map((p) => [...p]),
      route: this.pilot.route.map((p) => [...p]),
      sites: SITES.map((s) => [...s]),
      reports: this.reports.map((r) => ({ ...r })),
      status: this.status,
      event: this.event,
      heading: this.heading,
      replans: this.pilot.replans,
      block: this.boulder ? [...this.boulder] : null,
      metres: (this.path.length - 1) * STEP,
      alt: this.alt,
      phase: this.phase,
      picked: this.picked,
      scan: this.scan.map((q) => [...q]),
      poses: this.poses(),
    };
  }
}
