const $ = (i) => document.getElementById(i),
  NS = [0, 1, 2, 3, 4, 5],
  EV = [0, 1, 2, 3, 4],
  calm = matchMedia("(prefers-reduced-motion:reduce)");

/* ---------- the API ---------- */
const get = (address) => fetch(address).then((answer) => answer.json());
// Give every line of the answer as soon as it arrives.
async function* stream(address, settings) {
  const answer = await fetch(address, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(settings),
  });
  const reader = answer.body.pipeThrough(new TextDecoderStream()).getReader();
  let text = "";
  for (let part = await reader.read(); !part.done; part = await reader.read()) {
    const lines = (text + part.value).split("\n");
    text = lines.pop(); // the last line may not be complete yet
    for (const line of lines) yield JSON.parse(line);
  }
}
const { areas, planning_days: DAYS } = await get("/api/setup");
const SIZES = ["Small", "Medium", "Large"]; // the typical shortage on each of the DAYS
const getForecast = (day) => get(`/api/forecast?day=${DAYS[day]}`);

const SHARE = areas.map((a) => a.share),
  KEY = new Set(areas.filter((a) => a.essential).map((a) => a.area - 1)),
  ALL = SHARE.map((_, i) => i);
const PRI = [
  ["Default", 50, 30, 20],
  ["Equal", 33, 33, 33],
  ["Grid safety first", 70, 20, 10],
  ["Essential first", 30, 50, 20],
  ["Fairness first", 30, 20, 50],
];
const NAMES = [
    "Plain GA",
    "Hybrid GA with hill climbing",
    "Hybrid GA with tabu search",
    "Greedy method",
  ],
  BEST = "Hybrid GA with hill climbing", // the best method in the final test
  WEEKS = ["Typical", "Bad"];
const FIRST = { day: DAYS.indexOf("2024-05-02"), pri: 0 }; // the first run, when nothing is saved yet
let S = { ...FIRST, method: "Plain GA", ev: 0, hr: 2, week: 0, area: null, made: FIRST },
  timer = 0,
  busy = 0,
  stepOn = 0;
let forecast = await getForecast(FIRST.day),
  timetables = null, // filled by showRun
  histories = {};
const num = (x) => Math.round(x).toLocaleString("en-GB");
const priOf = (run) => {
  const weights = [run.grid_safety, run.essential_services, run.fairness];
  return PRI.findIndex(([, ...mix]) => String(mix) === String(weights));
};
const at = (first, e) => {
    const [y, m, d] = first.split("-");
    return new Date(y, m - 1, +d + e);
  },
  date = (e, o) => at(DAYS[S.made.day], e).toLocaleDateString("en-GB", o),
  hour = (h) => 17 + h + ":00";
const PLUS = '<svg viewBox="0 0 10 10" aria-hidden="true"><path d="M5 1v8M1 5h8"/></svg>';

/* ---------- plans: a list of 60 areas and 5 dividers becomes 6 lists, one for each hour ---------- */
const split = (list) => {
  const hours = [[]];
  for (const x of list) x > 60 ? hours.push([]) : hours.at(-1).push(x - 1);
  return hours;
};
const EMPTY = EV.map(() => NS.map(() => []));
const plan = () => (timetables ? timetables[S.method].plan : EMPTY),
  need = (e, h, w = S.week) => forecast.shortage[WEEKS[w].toLowerCase()][e][h];
function run(e, h) {
  const mw = need(e, h),
    off = [];
  let c = 0;
  for (const a of plan()[e][h]) {
    if (c >= mw) break;
    off.push(a);
    c += SHARE[a] * forecast.demand[e][h];
  }
  return { mw, off, cov: Math.min(c, mw), left: Math.max(mw - c, 0) };
}
// Made-up services for the 9 essential areas: full name, short name and icon. They do not change the GA.
// The icons are from Lucide (lucide.dev, ISC licence), except the government building.
const SERVICES = {
  6: [
    "Fire and rescue",
    "Fire",
    "M12 3q1 4 4 6.5t3 5.5a1 1 0 0 1-14 0 5 5 0 0 1 1-3 1 1 0 0 0 5 0c0-2-1.5-3-1.5-5q0-2 2.5-4",
  ],
  11: [
    "Telecommunications",
    "Telecom",
    "M4.9 16.1C1 12.2 1 5.8 4.9 1.9M7.8 4.7a6.14 6.14 0 0 0-.8 7.5M14 9a2 2 0 1 1-4 0a2 2 0 1 1 4 0M16.2 4.8c2 2 2.26 5.11.8 7.47M19.1 1.9a9.96 9.96 0 0 1 0 14.1M9.5 18h5M8 22l4-11 4 11",
  ],
  22: [
    "Hospital",
    "Hospital",
    "M12 7v4M14 21v-3a2 2 0 0 0-4 0v3M14 9h-4M18 11h2a2 2 0 0 1 2 2v6a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2v-9a2 2 0 0 1 2-2h2M18 21V5a2 2 0 0 0-2-2H8a2 2 0 0 0-2 2v16",
  ],
  30: [
    "Police station",
    "Police",
    "M20 13c0 5-3.5 7.5-7.66 8.95a1 1 0 0 1-.67-.01C7.5 20.5 4 18 4 13V6a1 1 0 0 1 1-1c2 0 4.5-1.2 6.24-2.72a1.17 1.17 0 0 1 1.52 0C14.51 3.81 17 5 19 5a1 1 0 0 1 1 1z",
  ],
  35: [
    "Seaport",
    "Seaport",
    "M12 10.189V14M12 2v3M19 13V7a2 2 0 0 0-2-2H7a2 2 0 0 0-2 2v6M19.38 20A11.6 11.6 0 0 0 21 14l-8.188-3.639a2 2 0 0 0-1.624 0L3 14a11.6 11.6 0 0 0 2.81 7.76M2 21c.6.5 1.2 1 2.5 1 2.5 0 2.5-2 5-2 1.3 0 1.9.5 2.5 1s1.2 1 2.5 1c2.5 0 2.5-2 5-2 1.3 0 1.9.5 2.5 1",
  ],
  37: [
    "Water supply",
    "Water",
    "M7 16.3c2.2 0 4-1.83 4-4.05 0-1.16-.57-2.26-1.71-3.19S7.29 6.75 7 5.3c-.29 1.45-1.14 2.84-2.29 3.76S3 11.1 3 12.25c0 2.22 1.8 4.05 4 4.05zM12.56 6.6A10.97 10.97 0 0 0 14 3.02c.5 2.5 2 4.9 4 6.5s3 3.5 3 5.5a6.98 6.98 0 0 1-11.91 4.97",
  ],
  54: [
    "Electricity control centre",
    "Power control",
    "M4 14a1 1 0 0 1-.78-1.63l9.9-10.2a.5.5 0 0 1 .86.46l-1.92 6.02A1 1 0 0 0 13 10h7a1 1 0 0 1 .78 1.63l-9.9 10.2a.5.5 0 0 1-.86-.46l1.92-6.02A1 1 0 0 0 11 14z",
  ],
  56: [
    "Government emergency centre",
    "Government",
    "M2 21h20M5 21V5a2 2 0 0 1 2-2h5a2 2 0 0 1 2 2v16M14 9h3a2 2 0 0 1 2 2v10M9 12h1",
  ],
  60: [
    "Airport",
    "Airport",
    "M17.8 19.2 16 11l3.5-3.5C21 6 21.5 4 21 3c-1-.5-3 0-4.5 1.5L13 8 4.8 6.2c-.5-.1-.9.1-1.1.5l-.3.5c-.2.5-.1 1 .3 1.3L9 12l-2 3H4l-1 1 3 2 2 3 1-1v-3l3-2 3.5 5.3c.3.4.8.5 1.3.3l.5-.2c.4-.3.6-.7.5-1.2z",
  ],
};
const tag = (a) => `Area ${a + 1}${KEY.has(a) ? ", " + SERVICES[a + 1][0].toLowerCase() : ""}`;
const pressed = (list, on) =>
  list
    .map((t, i) => `<button type="button" data-i="${i}" aria-pressed="${i === on}">${t}</button>`)
    .join("");
const chip = (a) =>
  `<li><button type="button" class="chip cut${S.area === a ? " pick" : ""}" data-a="${a}" aria-label="${tag(a)}, cut">${KEY.has(a) ? PLUS : ""}${a + 1}</button></li>`;

/* ---------- map ---------- */
const CX = 600,
  CY = 362,
  map = $("map"),
  world = $("world"),
  over = $("over"),
  sel = $("sel");
world.innerHTML =
  [230, 460, 690, 920]
    .map((r) => `<circle class="ring" cx="${CX}" cy="${CY}" r="${r}"/>`)
    .join("") +
  MAP.land.map((d) => `<path class="land" d="${d}"/>`).join("") +
  MAP.parks.map((d) => `<path class="park" d="${d}"/>`).join("") +
  MAP.areas.map((a, i) => `<path class="a" data-a="${i}" d="${a[0]}"/>`).join("") +
  MAP.roads.map((d) => `<path class="main" d="${d}"/>`).join("");
// A cross on the whole map. Zoomed in, a dark tag with the icon and the short name.
const badge = (name, short, icon) =>
  `<g class="plus"><g class="cross"><circle r="9"/><path d="M-4 0h8M0 -4v8"/></g><g class="tag"><rect y="-11" height="22" rx="11"/><path transform="translate(4 -7) scale(.6)" d="${icon}"/><text x="23">${short}</text></g></g>`;
over.innerHTML =
  ALL.map(
    (i) =>
      `<g data-g="${i}"><circle class="edge" r="6"/>${KEY.has(i) ? badge(...SERVICES[i + 1]) : ""}<text>${i + 1}</text></g>`,
  ).join("") +
  '<g class="name"><path class="pin" fill-rule="evenodd" d="M8 0a8 8 0 0 1 8 8c0 5.200-4.800 9.300-8 13C4.800 17.300 0 13.200 0 8a8 8 0 0 1 8-8zM8 5a3 3 0 1 0 0 6a3 3 0 1 0 0-6z"/><text>Golden Palms Island</text></g><text class="sea"><tspan x="0">Meridian</tspan><tspan x="0" dy="1.25em">Ocean</tspan></text>';
const blocks = [...world.querySelectorAll(".a")],
  boxes = blocks.map((b) => b.getBBox()),
  low = boxes.map((r) => Math.min(r.width, r.height)),
  marks = [...over.querySelectorAll("[data-g]")].map((g) => ({
    g,
    t: g.querySelector(":scope > text"),
    p: g.querySelector(".plus"),
    e: g.querySelector(".edge"),
  }));
// Camera: the city point shown at the middle of the free space, and the zoom as a logarithm.
const cam = { x: CX, y: CY, z: 0 },
  vel = { x: 0, y: 0, z: 0 },
  goal = { x: CX, y: CY, z: 0 };
let box = { w: 1, h: 1, l: 0, t: 0, r: 1, b: 1, fit: 1 },
  raf = 0,
  last = 0,
  auto = false,
  state = [];
const SPAN = { w: 1130, h: 660 },
  MAXZ = Math.log(5);
function measure() {
  const H = map.getBoundingClientRect();
  if (!H.width) return;
  const p = H.width < 500 ? 12 : 24,
    l = p,
    r = H.width - p,
    t = p,
    b = H.height - p;
  box = { w: H.width, h: H.height, l, t, r, b, fit: Math.min((r - l) / SPAN.w, (b - t) / SPAN.h) };
  paint();
}
const scale = () => box.fit * Math.exp(cam.z),
  mid = () => [(box.l + box.r) / 2, (box.t + box.b) / 2];
const toScreen = (x, y) => {
  const k = scale(),
    [mx, my] = mid();
  return [mx + (x - cam.x) * k, my + (y - cam.y) * k];
};
function limits(z) {
  const k = box.fit * Math.exp(z),
    dx = Math.max(0, (SPAN.w - (box.r - box.l) / k) / 2),
    dy = Math.max(0, (SPAN.h - (box.b - box.t) / k) / 2);
  return { x: [CX - dx, CX + dx], y: [CY - dy, CY + dy] };
}
const clamp = (v, [a, b]) => Math.min(b, Math.max(a, v));
function paint() {
  const k = scale(),
    [mx, my] = mid(),
    tf = `translate(${mx - cam.x * k} ${my - cam.y * k}) scale(${k})`;
  world.setAttribute("transform", tf);
  sel.setAttribute("transform", tf);
  $("sweep").style.left = mx + (CX - cam.x) * k + "px";
  $("sweep").style.top = my + (CY - cam.y) * k + "px";
  const small = k < 0.5,
    fs = Math.min(17, Math.max(11, k * 19)),
    deep = cam.z > 0.5;
  over.classList.toggle("deep", deep);
  // Names sit in the water, so they never cover an area.
  const wide = box.w > 500,
    put = (q, x, y, size) => {
      const t = over.querySelector(q),
        [a, b] = toScreen(x, y);
      t.setAttribute("transform", `translate(${a.toFixed(1)} ${b.toFixed(1)})`);
      t.setAttribute("font-size", size);
    };
  const f = wide ? 19 : 14;
  put(".name", wide ? 200 : 360, wide ? 38 : -18, f);
  over
    .querySelector(".pin")
    .setAttribute("transform", `translate(${-5.35 * f} ${-0.56 * f}) scale(${f / 19})`);
  over.querySelector(".name text").setAttribute("x", -4.25 * f);
  put(".sea", wide ? 1085 : 1075, wide ? 640 : 668, wide ? 16 : 12);
  marks.forEach((m, i) => {
    const s = state[i],
      [x, y] = toScreen(MAP.areas[i][1], MAP.areas[i][2]),
      pad = 14,
      L = 0,
      R = box.w,
      T = 0,
      B = box.h,
      out = x < L || x > R || y < T || y > B,
      bb = boxes[i],
      [bx, by] = toScreen(bb.x, bb.y),
      gone =
        out &&
        (bx + bb.width * k < L + 12 || bx > R - 12 || by + bb.height * k < T + 12 || by > B - 12);
    const showEdge = s === "cut" && gone && cam.z > 0.05;
    m.e.style.display = showEdge ? "" : "none";
    const label =
      !out &&
      (low[i] * k > fs * (m.p ? 2.6 : 0.95) || S.area === i) &&
      (s === "cut" || S.area === i || deep);
    m.t.style.display = label ? "" : "none";
    if (m.p) m.p.style.display = showEdge ? "none" : "";
    const px = showEdge ? Math.min(R - pad, Math.max(L + pad, x)) : x;
    let py = showEdge ? Math.min(B - pad, Math.max(T + pad, y)) : y;
    if (showEdge && px > R - 70 && py < 78) py = 78;
    m.g.setAttribute("transform", `translate(${px.toFixed(1)} ${py.toFixed(1)})`);
    if (label) m.t.setAttribute("font-size", fs);
    if (m.p) {
      const r = small ? 0.72 : 1;
      m.p.setAttribute(
        "transform",
        label
          ? `translate(0 ${-fs * 0.72}) scale(${deep ? Math.max(0.8, fs / 17) : r * 0.9})`
          : `scale(${r})`,
      );
      m.t.setAttribute("y", fs * (deep ? 0.8 : 0.62));
      if (deep) fitTag(m.p, i, label ? -fs * 0.72 : 0, k);
    }
  });
}
// The short name shows only when the tag stays inside its area.
function fitTag(mark, i, y, k) {
  const g = mark.querySelector(".tag"),
    full = 32 + g.querySelector("text").getComputedTextLength(),
    [, cx, cy] = MAP.areas[i];
  const fits = [-1, 1].every((a) =>
    [-14, 14].every((b) =>
      blocks[i].isPointInFill(new DOMPoint(cx + (a * (full / 2 + 4)) / k, cy + (y + b) / k)),
    ),
  );
  const w = fits ? full : 22;
  g.classList.toggle("short", !fits);
  g.setAttribute("transform", `translate(${-w / 2} 0)`);
  g.querySelector("rect").setAttribute("width", w);
}
function tick(now) {
  const dt = clamp((now - last) / 1000, [0.001, 0.032]),
    w = (2 * Math.PI) / 0.42;
  last = now;
  let moving = false;
  for (const a of ["x", "y", "z"]) {
    const d = cam[a] - goal[a],
      c = vel[a] + w * d,
      e = Math.exp(-w * dt);
    cam[a] = goal[a] + (d + c * dt) * e;
    vel[a] = (vel[a] - w * c * dt) * e;
    if (
      Math.abs(cam[a] - goal[a]) > (a === "z" ? 0.0006 : 0.05) ||
      Math.abs(vel[a]) > (a === "z" ? 0.002 : 0.5)
    )
      moving = true;
    else {
      cam[a] = goal[a];
      vel[a] = 0;
    }
  }
  paint();
  raf = moving ? requestAnimationFrame(tick) : 0;
}
function go(x, y, z) {
  goal.z = clamp(z, [0, MAXZ]);
  const L = limits(goal.z);
  goal.x = clamp(x, L.x);
  goal.y = clamp(y, L.y);
  map.classList.toggle("in", goal.z > 0.05);
  if (calm.matches) {
    Object.assign(cam, goal);
    vel.x = vel.y = vel.z = 0;
    return paint();
  }
  if (!raf) {
    last = performance.now();
    raf = requestAnimationFrame(tick);
  }
}
const halt = () => {
  cancelAnimationFrame(raf);
  raf = 0;
  vel.x = vel.y = vel.z = 0;
};
// Zoom around a screen point, so the place under the pointer stays there.
function zoomAt(sx, sy, dz) {
  const z = clamp(goal.z + dz, [0, MAXZ]),
    [mx, my] = mid(),
    k0 = box.fit * Math.exp(goal.z),
    k1 = box.fit * Math.exp(z);
  auto = false;
  go(goal.x + (sx - mx) * (1 / k0 - 1 / k1), goal.y + (sy - my) * (1 / k0 - 1 / k1), z);
}
$("zin").onclick = () => zoomAt(...mid(), 0.55);
$("zout").onclick = () => zoomAt(...mid(), -0.55);
$("zfit").onclick = () => {
  auto = false;
  go(CX, CY, 0);
};
map.addEventListener(
  "wheel",
  (e) => {
    if (!e.ctrlKey && !e.metaKey) return;
    e.preventDefault();
    const r = map.getBoundingClientRect();
    zoomAt(e.clientX - r.left, e.clientY - r.top, -e.deltaY * 0.008);
  },
  { passive: false },
);
map.addEventListener("dblclick", (e) => {
  const r = map.getBoundingClientRect();
  zoomAt(e.clientX - r.left, e.clientY - r.top, 0.7);
});
const fingers = new Map();
let grab = null,
  moved = false;
const band = (v, [a, b], size) => {
  const o = v < a ? v - a : v > b ? v - b : 0;
  return o ? clamp(v, [a, b]) + (o * size * 0.55) / (size + 0.55 * Math.abs(o)) : v;
};
map.addEventListener("pointerdown", (e) => {
  fingers.set(e.pointerId, e);
  moved = false;
  if (fingers.size === 2) {
    const [a, b] = [...fingers.values()];
    halt();
    grab = { pinch: Math.hypot(a.clientX - b.clientX, a.clientY - b.clientY), z: cam.z };
    moved = true;
    return;
  }
  halt();
  Object.assign(goal, cam);
  grab = {
    sx: e.clientX,
    sy: e.clientY,
    x: cam.x,
    y: cam.y,
    log: [[e.timeStamp, e.clientX, e.clientY]],
    on: false,
  };
});
map.addEventListener("pointermove", (e) => {
  if (!fingers.has(e.pointerId) || !grab) return;
  fingers.set(e.pointerId, e);
  if (grab.pinch) {
    if (fingers.size < 2) return;
    const [a, b] = [...fingers.values()];
    cam.z = goal.z = clamp(
      grab.z + Math.log(Math.hypot(a.clientX - b.clientX, a.clientY - b.clientY) / grab.pinch),
      [0, MAXZ],
    );
    const L = limits(cam.z);
    cam.x = goal.x = clamp(cam.x, L.x);
    cam.y = goal.y = clamp(cam.y, L.y);
    auto = false;
    return paint();
  }
  const dx = e.clientX - grab.sx,
    dy = e.clientY - grab.sy;
  if (!grab.on) {
    if (Math.hypot(dx, dy) < 8) return;
    grab.on = true;
    moved = true;
    grab.sx = e.clientX;
    grab.sy = e.clientY;
    map.setPointerCapture(e.pointerId);
    map.classList.add("drag");
    return;
  }
  const k = scale(),
    L = limits(cam.z);
  cam.x = band(grab.x - dx / k, L.x, 300);
  cam.y = band(grab.y - dy / k, L.y, 300);
  grab.log.push([e.timeStamp, e.clientX, e.clientY]);
  if (grab.log.length > 5) grab.log.shift();
  paint();
});
function drop(e) {
  if (!fingers.delete(e.pointerId)) return;
  map.classList.remove("drag");
  if (grab?.pinch) {
    if (!fingers.size) grab = null;
    return go(cam.x, cam.y, cam.z);
  }
  if (grab?.on) {
    const a = grab.log[0],
      k = scale(),
      dt = (e.timeStamp - a[0]) / 1000;
    auto = false;
    if (dt > 0 && e.timeStamp - grab.log.at(-1)[0] < 80) {
      vel.x = -(grab.log.at(-1)[1] - a[1]) / dt / k;
      vel.y = -(grab.log.at(-1)[2] - a[2]) / dt / k;
    }
    go(cam.x + vel.x * 0.3, cam.y + vel.y * 0.3, cam.z);
  } else go(cam.x, cam.y, cam.z);
  grab = null;
}
addEventListener("pointerup", drop);
addEventListener("pointercancel", drop);
map.addEventListener("click", (e) => {
  if (moved) return;
  const b = e.target.closest(".a");
  if (!b) {
    if (S.area !== null) choose(null);
    return;
  }
  const a = +b.dataset.a;
  choose(S.area === a ? null : a);
});
function choose(a, scroll) {
  stop();
  S.area = a;
  if (a !== null) {
    auto = auto || goal.z < 0.05;
    go(MAP.areas[a][1], MAP.areas[a][2], Math.max(goal.z, 0.75));
  } else if (auto) {
    auto = false;
    go(CX, CY, 0);
  }
  draw();
  if (scroll && a !== null)
    $("v-plan").scrollIntoView({ behavior: calm.matches ? "auto" : "smooth", block: "start" });
}
function ping(i) {
  if (calm.matches) return;
  const c = document.createElementNS("http://www.w3.org/2000/svg", "circle");
  c.setAttribute("class", "ping");
  c.setAttribute("r", 10);
  marks[i].g.append(c);
  c.animate(
    [
      { r: "10px", opacity: 0.9 },
      { r: "40px", opacity: 0 },
    ],
    { duration: 700, easing: "cubic-bezier(.2,.7,.3,1)" },
  ).onfinish = () => c.remove();
}

/* ---------- plan view ---------- */
function draw() {
  const now = run(S.ev, S.hr),
    old = state;
  state = ALL.map((a) => (now.off.includes(a) ? "cut" : ""));
  blocks.forEach((b, i) => b.setAttribute("class", "a " + state[i]));
  marks.forEach((m, i) => m.g.setAttribute("class", state[i] + (S.area === i ? " pick" : "")));
  if (old.length && !$("v-plan").hidden)
    state.forEach((s, i) => s === "cut" && old[i] !== "cut" && ping(i));
  sel.toggleAttribute("hidden", S.area === null);
  sel.style.display = S.area === null ? "none" : "";
  if (S.area !== null) sel.setAttribute("d", MAP.areas[S.area][0]);
  $("clock").innerHTML =
    `<b>${hour(S.hr)}</b><span>${date(S.ev, { weekday: "short", day: "numeric", month: "short", year: "numeric" })}</span>`;
  $("method").firstElementChild.textContent = S.method;
  $("method").setAttribute("aria-label", "Timetable: " + S.method);
  $("week").innerHTML = pressed(
    WEEKS.map((w) => w + " week"),
    S.week,
  );
  $("info").innerHTML = S.area === null ? hourInfo(now) : areaInfo(S.area);
  let mw = 0,
    cov = 0,
    hrs = 0,
    key = 0;
  EV.forEach((e) =>
    NS.forEach((h) => {
      const r = run(e, h);
      mw += r.mw;
      cov += r.cov;
      hrs += r.off.length;
      key += r.off.filter((a) => KEY.has(a)).length;
    }),
  );
  $("totals").innerHTML = [
    [mw ? Math.floor((100 * cov) / mw + 1e-6) + "%" : "None", "of the shortage covered"],
    [hrs, "one-hour cuts in 5 evenings"],
    [key, "of them in essential areas"],
  ]
    .map(([b, t]) => `<div><b>${b}</b><span>${b === "None" ? "no shortage" : t}</span></div>`)
    .join("");
  $("play").innerHTML = timer
    ? '<svg viewBox="0 0 20 20"><path d="M6 4h2.5v12H6zM11.500 4H14v12h-2.500z"/></svg>'
    : '<svg viewBox="0 0 20 20"><path d="M6.500 3.800v12.400L16.500 10z"/></svg>';
  $("play").setAttribute("aria-label", timer ? "Pause" : "Play the 5 evenings");
  const top = Math.max(1, ...EV.flatMap((e) => NS.map((h) => need(e, h, 1)))),
    n = S.ev * 6 + S.hr;
  $("bars").innerHTML = EV.flatMap((e) =>
    NS.map((h) => {
      const v = need(e, h);
      return `<i class="${e * 6 + h === n ? "on " : ""}${v ? "" : "zero"}" style="--h:${(8 + (92 * v) / top).toFixed(1)}%"></i>`;
    }),
  ).join("");
  $("dates").innerHTML = EV.map(
    (e) =>
      `<span class="${e === S.ev ? "on" : ""}">${date(e, innerWidth < 560 ? { weekday: "short" } : { weekday: "short", day: "numeric" })}</span>`,
  ).join("");
  const t = $("track");
  t.setAttribute("aria-valuenow", n);
  t.setAttribute(
    "aria-valuetext",
    `${date(S.ev, { weekday: "long" })} ${hour(S.hr)}, shortage ${num(need(S.ev, S.hr))} MW, ${now.off.length} areas cut`,
  );
  if (!scrub) slide(n);
  $("rhead").textContent = `${date(S.ev, { weekday: "long" })}'s timetable`;
  $("eve2").innerHTML = pressed(
    EV.map((e) => date(e, { weekday: innerWidth < 700 ? "short" : "long" })),
    S.ev,
  );
  $("timetable").innerHTML = NS.map((h) => {
    const r = run(S.ev, h);
    return `<div class="hrrow ${h === S.hr ? "now" : ""}"><b>${hour(h)}</b><ul class="chips">${r.off.map(chip).join("")}</ul><span class="note">${r.mw ? num(r.mw) + " MW short" : "No shortage"}</span></div>`;
  }).join("");
  paint();
  drawForecast();
  drawGA();
}
function hourInfo(n) {
  const head = n.mw
    ? `<b>${n.off.length}</b><span>${n.off.length === 1 ? "area" : "areas"} without power</span>`
    : `<b>0</b><span>areas without power</span>`;
  const left = !n.mw
    ? "Nothing to cover"
    : n.left > 0.5
      ? `${num(n.left)} MW not covered`
      : "All covered";
  const order = n.off.length
    ? `<div><span class="note">Order of cuts</span><ul class="chips" id="order">${n.off.map(chip).join("")}</ul></div>`
    : "";
  return `<div class="big">${head}</div><div><div class="top"><span class="note">Shortage</span><strong>${num(n.mw)} MW</strong></div><div class="meter"><i style="width:${n.mw ? (100 * n.cov) / n.mw : 0}%"></i></div><span class="note">${left}</span></div>${order}`;
}
function areaInfo(a) {
  let total = 0;
  const rows = EV.map((e) => {
    const h = NS.find((h) => plan()[e][h].includes(a)),
      cut = run(e, h).off.includes(a);
    total += cut;
    return `<li class="${cut ? "off" : "ok"}"><button type="button" data-go="${e * 6 + h}"><span>${date(e, { weekday: "long" })}</span><strong>${cut ? `${hour(h)} to ${hour(h + 1)}` : "Power stays on"}</strong></button></li>`;
  }).join("");
  return `<div><div class="top"><h3>Area ${a + 1}</h3><button type="button" class="quiet" id="back" style="font-size:15px;min-height:40px">Close</button></div><p class="note" style="margin-top:4px">${KEY.has(a) ? `<span class="service"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="${SERVICES[a + 1][2]}"/></svg>${SERVICES[a + 1][0]}</span>` : ""}${(SHARE[a] * 100).toFixed(1)}% of the power used</p></div><div class="big"><b>${total}</b><span>${total === 1 ? "hour" : "hours"} without power</span></div><ul class="eves">${rows}</ul>`;
}

/* ---------- timeline ---------- */
let scrub = null,
  hx = 0,
  hv = 0,
  ht = 0,
  hraf = 0,
  hlast = 0;
const cell = () => $("track").clientWidth / 30,
  place = () => {
    $("head").style.width = cell() + "px";
    $("head").style.transform = `translateX(${hx}px)`;
  };
function slide(n, jump) {
  ht = n * cell();
  if (jump || calm.matches || !hlast) {
    hx = ht;
    hv = 0;
    hlast = 1;
    return place();
  }
  if (!hraf) {
    hlast = performance.now();
    hraf = requestAnimationFrame(slideTick);
  }
}
function slideTick(now) {
  const dt = clamp((now - hlast) / 1000, [0.001, 0.032]),
    w = (2 * Math.PI) / 0.3,
    d = hx - ht,
    c = hv + w * d,
    e = Math.exp(-w * dt);
  hlast = now;
  hx = ht + (d + c * dt) * e;
  hv = (hv - w * c * dt) * e;
  const m = Math.abs(hx - ht) > 0.2 || Math.abs(hv) > 2;
  if (!m) {
    hx = ht;
    hv = 0;
  }
  place();
  hraf = m ? requestAnimationFrame(slideTick) : 0;
}
function setHour(n) {
  if (n === S.ev * 6 + S.hr) return;
  S.ev = Math.floor(n / 6);
  S.hr = n % 6;
  draw();
}
const track = $("track"),
  follow = (e) => {
    const r = track.getBoundingClientRect(),
      x = clamp(e.clientX - r.left, [0, r.width - 1]);
    hx = clamp(x - cell() / 2, [0, r.width - cell()]);
    place();
    setHour(Math.floor(x / cell()));
  };
track.addEventListener("pointerdown", (e) => {
  stop();
  cancelAnimationFrame(hraf);
  hraf = 0;
  hv = 0;
  scrub = e.pointerId;
  track.setPointerCapture(e.pointerId);
  follow(e);
});
track.addEventListener("pointermove", (e) => {
  if (scrub === e.pointerId) follow(e);
});
const endScrub = () => {
  if (scrub === null) return;
  scrub = null;
  slide(S.ev * 6 + S.hr);
};
track.addEventListener("pointerup", endScrub);
track.addEventListener("pointercancel", endScrub);
track.addEventListener("keydown", (e) => {
  const n = S.ev * 6 + S.hr,
    k = {
      ArrowRight: n + 1,
      ArrowUp: n + 1,
      ArrowLeft: n - 1,
      ArrowDown: n - 1,
      PageUp: n + 6,
      PageDown: n - 6,
      Home: 0,
      End: 29,
    }[e.key];
  if (k === undefined) return;
  e.preventDefault();
  stop();
  setHour(clamp(k, [0, 29]));
});
function stop() {
  if (timer) {
    clearInterval(timer);
    timer = 0;
    draw();
  }
}
$("play").onclick = () => {
  if (timer) return stop();
  if (S.ev * 6 + S.hr === 29) S.ev = S.hr = 0;
  timer = setInterval(() => {
    const n = S.ev * 6 + S.hr;
    n < 29 ? setHour(n + 1) : stop();
  }, 1000);
  draw();
};

/* ---------- charts ---------- */
const rowsOf = (list, show, max = Math.max(...list.map((r) => r[1]))) =>
  `<div class="rows">` +
  list
    .map(
      ([n, v, t]) =>
        `<div class="row ${n === BEST ? "us" : ""}"><span>${n}</span><span>${t || show(v)}</span><i style="width:${(100 * v) / max}%"></i></div>`,
    )
    .join("") +
  "</div>";
const gene = (x, c = "") => `<span class="gene ${c}">${x}</span>`,
  line = (name, list, on = []) =>
    `<div class="gr"><span>${name}</span>${list.map((x, i) => gene(x === null ? "" : x, x === null ? "none" : on.includes(i) ? "mark" : "")).join("")}</div>`;
// The crossover example from the lecture: keep a section of parent 1, then fill up in the order of parent 2.
const P1 = [9, 3, 7, 1, 6, 2, 8, 4, 5],
  P2 = [1, 2, 3, 4, 5, 6, 7, 8, 9],
  A = 3,
  B = 7;
const child = (() => {
  const keep = P1.slice(A, B),
    rest = [...P2.slice(B), ...P2.slice(0, B)].filter((x) => !keep.includes(x)),
    out = P1.map(() => 0);
  keep.forEach((x, i) => (out[A + i] = x));
  rest.forEach((x, i) => (out[(B + i) % 9] = x));
  return out;
})();
const swap = (l, a, b) => l.map((x, i) => (i === a ? l[b] : i === b ? l[a] : x));
// The settings of every GA in app/optimisation/hybrid.py. Crossover and mutation are in percent.
const GAS = {
  "Plain GA": { size: 10, players: 5, crossover: 45, mutation: 91 },
  "Hybrid GA with hill climbing": {
    size: 10,
    players: 5,
    crossover: 65,
    mutation: 44,
    search: "Hill climbing",
    how: "Check 50 neighbours of the best timetable and move to the best one. Stop when none is better, or after 16 steps.",
  },
  "Hybrid GA with tabu search": {
    size: 50,
    players: 3,
    crossover: 51,
    mutation: 54,
    search: "Tabu search",
    how: "Check 50 neighbours of the best timetable and move to the best one, even if it is worse. Do not move the same area again. Do this 4 times and keep the best timetable.",
  },
};
const makeSteps = ({ size, players, crossover, mutation, search, how }, generations) => [
  [
    "Initialisation",
    `Start with ${size} timetables: 1 from the greedy method and ${size - 1} random.`,
  ],
  [
    "Fitness evaluation",
    "Test each timetable on 300 possible weeks. A low cost gives a high fitness.",
    () => `<p class="formula">Fitness = 1 / (1 + cost)</p>`,
  ],
  ...(search
    ? [
        [
          search,
          how,
          () => line("Before", child, [1, 7]) + line("Neighbour", swap(child, 1, 7), [1, 7]),
        ],
      ]
    : []),
  [
    "Parent selection",
    `A tournament picks ${players} timetables at random, and the best of them becomes a parent.`,
  ],
  [
    "Crossover",
    `Order crossover keeps a section of parent 1 and fills in the rest in parent 2's order. It is used ${crossover}% of the time.`,
    () =>
      line("Parent 1", P1, [3, 4, 5, 6]) +
      line("Parent 2", P2) +
      line("Child", child, [3, 4, 5, 6]),
  ],
  [
    "Mutation",
    `Swap two genes, or move one. This happens to ${mutation}% of the children.`,
    () => line("Before", child, [2, 5]) + line("After", swap(child, 2, 5), [2, 5]),
  ],
  [
    "Survivor selection",
    `The best 2 always stay (elitism), and ${size - 2} children replace the rest.`,
  ],
  [
    "Termination",
    "Stop when about 5,000 timetables have been tried. The best one is the answer.",
    () =>
      `<p class="formula">${generations} generations</p><div class="meter"><i style="width:100%"></i></div>`,
  ],
];
function drawSteps() {
  const generations = histories[S.method].length - 1,
    steps = makeSteps(GAS[S.method], generations);
  stepOn = Math.min(stepOn, steps.length - 1);
  $("ganame").textContent = S.method;
  $("steps").parentElement.style.setProperty("--n", steps.length);
  $("steps").innerHTML = steps
    .map(
      ([n], i) =>
        `<button type="button" data-i="${i}" aria-pressed="${i === stepOn}"><span>${i + 1}</span><b>${n}</b></button>`,
    )
    .join("");
  const [, say, pic] = steps[stepOn];
  $("step").innerHTML =
    `<p class="say2">${say}</p>` +
    (pic ? `<div class="pic" aria-hidden="true">${pic()}</div>` : "");
  drawEdges();
}
// The arrows between the steps. Every second row runs backwards, so the next step is always beside or below.
function drawEdges() {
  const box = $("steps"),
    cols = +getComputedStyle(box).getPropertyValue("--cols"),
    buttons = [...box.querySelectorAll("button")];
  if (!box.offsetWidth) return;
  const generations = histories[S.method].length - 1;
  buttons.forEach((b, i) => {
    const row = Math.floor(i / cols),
      col = i % cols;
    b.style.gridArea = `${row + 1} / ${row % 2 ? cols - col : col + 1}`;
  });
  const places = buttons.map((b) => {
    const [x, y, w, h] = [b.offsetLeft, b.offsetTop, b.offsetWidth, b.offsetHeight];
    return { left: x, right: x + w, top: y, bottom: y + h, x: x + w / 2, y: y + h / 2 };
  });
  const paths = places.slice(1).map((to, i) => {
    const from = places[i];
    if (to.top !== from.top) return `M${from.x} ${from.bottom + 3}V${to.top - 4}`;
    return to.left > from.left
      ? `M${from.right + 3} ${from.y}H${to.left - 4}`
      : `M${from.left - 3} ${from.y}H${to.right + 4}`;
  });
  // The way back from survivor selection to fitness evaluation.
  const from = places.at(-2),
    to = places[1];
  let back, label;
  if (cols >= buttons.length) {
    back = `M${from.x} ${from.bottom + 3}v9q0 8-8 8H${to.x + 8}q-8 0-8-8V${to.bottom + 4}`;
    label = `x="${(from.x + to.x) / 2}" y="${from.bottom + 40}" text-anchor="middle"`;
  } else if (cols > 2) {
    const middle = (from.top + to.bottom) / 2;
    back =
      from.x === to.x
        ? `M${from.x} ${from.top - 3}V${to.bottom + 4}`
        : `M${from.x} ${from.top - 3}V${middle + 8}q0-8-8-8H${to.x + 8}q-8 0-8-8V${to.bottom + 4}`;
    label = `x="${from.x + 12}" y="${middle + 5}"`;
  } else {
    back = `M${from.right + 3} ${from.y}h3q8 0 8-8V${to.y + 8}q0-8-8-8H${to.right + 4}`;
    label = `transform="translate(${from.right + 23} ${(from.y + to.y) / 2}) rotate(90)" text-anchor="middle"`;
  }
  box.querySelector("svg")?.remove();
  box.insertAdjacentHTML(
    "beforeend",
    `<svg><marker id="arrow" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="8" markerHeight="8" markerUnits="userSpaceOnUse" orient="auto"><path d="M1 1l6 3-6 3z"/></marker>${[...paths, back].map((d) => `<path class="edge" d="${d}" marker-end="url(#arrow)"/>`).join("")}<text ${label}>Repeats for ${generations} generations</text></svg>`,
  );
}
function drawGA() {
  if ($("v-ga").hidden || !timetables) return;
  const res = timetables,
    e = S.ev,
    off = new Set(NS.flatMap((h) => run(e, h).off));
  $("eve4").innerHTML = pressed(
    EV.map((e) => date(e, { weekday: "short" })),
    e,
  );
  $("genes").innerHTML = plan()
    [e].map(
      (l, h) =>
        `<li><h4>${hour(h)}</h4><div>${l.map((a) => `<span class="gene ${off.has(a) ? "cut" : ""}" data-tip="${tag(a)}. ${off.has(a) ? "Cut" : "Not cut"} at ${hour(h)}">${a + 1}</span>`).join("")}${h < 5 ? `<span class="gene div" role="img" aria-label="Divider" data-tip="Divider: ${hour(h + 1)} comes next"><svg viewBox="0 0 16 16"><path d="M2.500 8h8M7 4.500L10.500 8 7 11.500M13.500 3v10"/></svg></span>` : ""}</div></li>`,
    )
    .join("");
  $("cutkey").textContent = `Cut in a ${WEEKS[S.week].toLowerCase()} week`;
  const w = PRI[S.made.pri].slice(1).map((x) => (x === 33 ? 1 / 3 : x / 100)),
    me = res[S.method].scores,
    base = res["Greedy method"].scores,
    part = [0, 1, 2].map((i) => me[i] / base[i]),
    cost = part.reduce((t, x, i) => t + w[i] * x, 0),
    fitOf = (n) => res[n].fitness,
    d = (x) => x.toFixed(3);
  $("calc").innerHTML =
    `<span class="eyebrow">Fitness function</span><h3>${S.method}</h3><div class="scroll"><table><thead><tr><th>Goal</th><th>This one</th><th>Greedy</th><th>Ratio</th><th>Weight</th></tr></thead><tbody>${[
      ["Shortage not covered, MWh", num],
      ["Hours cut in essential areas", (x) => x.toFixed(1)],
      ["Unfairness between areas", (x) => x.toFixed(2)],
    ]
      .map(
        ([t, f], i) =>
          `<tr><th>${t}</th><td>${f(me[i])}</td><td>${f(base[i])}</td><td>${d(part[i])}</td><td>${w[i].toFixed(2)}</td></tr>`,
      )
      .join(
        "",
      )}</tbody></table></div><div class="sum"><div><span>Cost =</span> ${part.map((x, i) => `${w[i].toFixed(2)} × ${d(x)}`).join(" + ")} <span>=</span> <b>${d(cost)}</b></div><div class="formula"><span>Fitness = 1 / (1 + ${d(cost)}) =</span> ${d(1 / (1 + cost))}</div></div>`;
  const order = [...NAMES].sort((a, b) => fitOf(b) - fitOf(a)),
    max = fitOf(order[0]);
  $("cost").innerHTML = `<div class="rows">${order
    .map((n) => {
      const bar = `<span>${n}</span><span>${d(fitOf(n))}</span><i style="width:${(100 * fitOf(n)) / max}%"></i>`;
      return GAS[n]
        ? `<button type="button" class="row ${n === S.method ? "us" : ""}" data-n="${n}" aria-pressed="${n === S.method}">${bar}</button>`
        : `<div class="row">${bar}</div>`;
    })
    .join("")}</div>`;
  drawSteps();
  drawHistory();
}
function frame(id, min, max, step, unit, show = num, below = 28) {
  const s = $(id),
    W = s.clientWidth,
    H = s.clientHeight,
    L = W < 500 ? 44 : 56,
    B = H - below,
    y = (v) => B - ((B - 26) * (v - min)) / (max - min);
  let o = "";
  for (let i = 0; min + i * step < max + step / 2; i++) {
    const v = min + i * step;
    o += `<line x1="${L}" x2="${W}" y1="${y(v)}" y2="${y(v)}" stroke="var(--line)"/><text x="${L - 10}" y="${y(v) + 4}" text-anchor="end">${show(v)}</text>`;
  }
  return { s, W, H, L, B, y, o: o + `<text x="0" y="10">${unit}</text>` };
}
function drawForecast() {
  if ($("v-forecast").hidden) return;
  const {
      demand,
      shortage: { typical: typ, bad },
    } = forecast,
    e = S.ev,
    name = date(e, { weekday: "long" }),
    top = (a) => a.indexOf(Math.max(...a)),
    mw = (x) => num(x) + "\u00a0MW";
  const d = top(demand[e]),
    t = top(typ[e]),
    b = top(bad[e]),
    most = Math.max(...demand.flat()),
    worst = Math.max(...bad.flat());
  $("eve3").innerHTML = pressed(
    EV.map((e) => date(e, { weekday: innerWidth < 700 ? "short" : "long" })),
    e,
  );
  $("fhead").textContent = `${name}'s forecast`;
  $("dsay").innerHTML =
    `Most power is needed at <b>${hour(d)}</b>, about <b>${mw(demand[e][d])}</b>.`;
  $("ssay").innerHTML =
    (typ[e][t] > 0
      ? `Up to <b>${mw(typ[e][t])}</b> in a typical week`
      : "Nothing in a typical week") + `, and up to <b>${mw(bad[e][b])}</b> in a bad week.`;
  const col = (h, big, tip, bars) =>
    `<div class="col ${big ? "big1" : ""}" data-tip="${name} ${hour(h)}. ${tip}"><div class="bar">${bars}</div><span>${hour(h)}</span></div>`;
  $("dcols").innerHTML = NS.map((h) =>
    col(
      h,
      h === d,
      `About ${num(demand[e][h])} MW needed`,
      `<b>${num(demand[e][h])}</b><i class="need" style="height:${(82 * demand[e][h]) / most}%"></i>`,
    ),
  ).join("");
  $("scols").innerHTML = NS.map((h) =>
    col(
      h,
      h === t,
      `${num(typ[e][h])} MW missing in a typical week, ${num(bad[e][h])} MW in a bad week`,
      `<b>${num(bad[e][h])}</b><i class="extra" style="height:${(82 * (bad[e][h] - typ[e][h])) / worst}%"></i><i class="typ" style="height:${(82 * typ[e][h]) / worst}%">${typ[e][h] / worst > 0.12 ? `<em>${num(typ[e][h])}</em>` : ""}</i>`,
    ),
  ).join("");
  $("sure").textContent =
    "Shortage in MW. The top number is a typical week (the middle one), and the lower number is a bad week (worse than 9 out of 10).";
  $("ftable").innerHTML =
    `<table><thead><tr><th>Evening</th>${NS.map((h) => `<th>${hour(h)}</th>`).join("")}</tr></thead><tbody>${EV.map((e) => `<tr><th>${date(e, { weekday: "long" })}</th>${NS.map((h) => `<td>${num(typ[e][h])}<br><span class="note">${num(bad[e][h])}</span></td>`).join("")}</tr>`).join("")}</tbody></table>`;
}
function drawHistory() {
  if ($("v-ga").hidden || !timetables) return;
  if (!$("hist").clientWidth) return requestAnimationFrame(drawHistory);
  const hist = histories[S.method],
    n = hist.length - 1,
    lo = Math.floor(10 * Math.min(...hist.map((p) => p[2]))) / 10,
    hi = Math.ceil(10 * hist[n][1]) / 10,
    f = frame("hist", lo, hi, 0.1, "Fitness", (v) => v.toFixed(1)),
    R = f.W - 92,
    x = (t) => f.L + ((R - f.L) * t) / n,
    cw = (R - f.L) / n;
  const path = (i, s) =>
      `<polyline fill="none" stroke-width="2.500" stroke-linejoin="round" stroke-linecap="round" ${s} points="${hist.map((p, g) => x(g) + "," + f.y(p[i])).join(" ")}"/>`,
    end = hist[n],
    apart = Math.max(0, 34 - (f.y(end[2]) - f.y(end[1]))) / 2;
  f.s.innerHTML =
    f.o +
    [0, 0.25, 0.5, 0.75, 1]
      .filter((share) => f.W > 500 || share * 2 === Math.round(share * 2))
      .map((share) => Math.round(share * n))
      .map((t) => `<text x="${x(t)}" y="${f.H - 4}" text-anchor="middle">${t}</text>`)
      .join("") +
    `<text x="${f.W}" y="${f.H - 4}" text-anchor="end">generation</text>` +
    path(2, 'stroke="var(--soft)" stroke-dasharray="1 6"') +
    path(1, 'stroke="var(--ink)"') +
    `<text class="k" x="${R + 12}" y="${f.y(end[1]) + 4 - apart}">Best ${end[1].toFixed(2)}</text><text x="${R + 12}" y="${f.y(end[2]) + 4 + apart}">Average</text>` +
    hist
      .map(
        (p, g) =>
          `<rect class="hit" rx="6" x="${x(g) - cw / 2}" y="18" width="${cw}" height="${f.B - 18}" data-tip="Generation ${g}. Best ${p[1].toFixed(3)}, average ${p[2].toFixed(3)}"/>`,
      )
      .join("");
}
function showTip(text, x, y) {
  const t = $("tip");
  t.style.opacity = text ? 1 : 0;
  if (!text) return;
  t.textContent = text;
  const w = t.offsetWidth;
  t.style.transform = `translate(${clamp(x - w / 2, [8, innerWidth - w - 8])}px,${Math.max(8, y - t.offsetHeight - 16)}px)`;
}
addEventListener("pointermove", (e) => {
  const h = e.target.closest?.("[data-tip]"),
    a = !grab && e.pointerType === "mouse" && e.target.closest?.("#map .a");
  const s = a
    ? `${tag(+a.dataset.a)}${state[+a.dataset.a] === "cut" ? ". Cut now" : ""}`
    : h?.dataset.tip;
  showTip(s, e.clientX, e.clientY);
});

/* ---------- GA settings ---------- */
const shortDay = (d) =>
  at(d, 0).toLocaleDateString("en-GB", { day: "numeric", month: "short", year: "numeric" });
function form() {
  $("days").innerHTML = DAYS.map(
    (d, i) =>
      `<button type="button" data-i="${i}" aria-pressed="${i === S.day}" aria-label="${SIZES[i]} shortage, first evening ${shortDay(d)}">${SIZES[i]}<small>${shortDay(d)}</small></button>`,
  ).join("");
  $("pris").innerHTML = PRI.map(
    ([n, ...v], i) =>
      `<button type="button" data-i="${i}" aria-pressed="${i === S.pri}" aria-label="${n}: safety ${v[0]}, essential ${v[1]}, fairness ${v[2]}"><span>${n}</span><span class="mix">${v.map((x) => `<i style="flex:${x}">${x}</i>`).join("")}</span></button>`,
  ).join("");
}
// A panel opened with the keyboard also gets the focus.
function pop(on, keyboard) {
  if (!on && busy) return;
  $("pop").classList.toggle("open", on);
  $("new").setAttribute("aria-expanded", on);
  if (on) {
    openHistory(false);
    $("days").last = null; // no glide when the panel opens
    form();
    if (keyboard) $("days").querySelector("[aria-pressed=true]").focus();
  } else {
    S.day = S.made.day;
    S.pri = S.made.pri;
  }
}
$("new").onclick = (e) => pop(!$("pop").classList.contains("open"), !e.detail);
$("pop").querySelector(".shut").onclick = () => {
  pop(false);
  $("new").focus();
};
addEventListener("keydown", (e) => {
  if (e.key !== "Escape") return;
  if ($("pop").classList.contains("open")) {
    pop(false);
    $("new").focus();
  } else if ($("runs").classList.contains("open")) {
    openHistory(false);
    $("past").focus();
  } else if (S.area !== null) choose(null);
});
addEventListener("pointerdown", (e) => {
  if ($("pop").classList.contains("open") && !e.target.closest("#pop,#new")) pop(false);
});
$("days").onclick = (e) => {
  const b = e.target.closest("button");
  if (b) {
    S.day = +b.dataset.i;
    form();
    focus(`#days [data-i="${S.day}"]`);
  }
};
$("pris").onclick = (e) => {
  const b = e.target.closest("button");
  if (b) {
    S.pri = +b.dataset.i;
    form();
    $("pris").children[S.pri].focus();
  }
};
/* ---------- history ---------- */
async function openHistory(on, keyboard) {
  if (on) {
    pop(false);
    $("runlist").innerHTML = (await get("/api/runs"))
      .map((run) => {
        const time = new Date(run.created_at.replace(" ", "T")).toLocaleString("en-GB", {
          day: "numeric",
          month: "short",
          hour: "2-digit",
          minute: "2-digit",
        });
        const best = Math.max(...Object.keys(GAS).map((name) => run.fitness[name]));
        return `<button type="button" data-id="${run.id}" aria-current="${run.id === S.id}"><span><b>${SIZES[DAYS.indexOf(run.day)]}, ${PRI[priOf(run)][0]}</b><small>${shortDay(run.day)} · Run ${time}</small></span><span>${best.toFixed(3)}<small>Best fitness</small></span></button>`;
      })
      .join("");
  }
  $("runs").classList.toggle("open", on);
  $("past").setAttribute("aria-expanded", on);
  if (on && keyboard) $("runlist").querySelector("[aria-current=true]").focus();
}
$("past").onclick = (e) => openHistory(!$("runs").classList.contains("open"), !e.detail);
$("runs").querySelector(".shut").onclick = () => {
  openHistory(false);
  $("past").focus();
};
$("runlist").onclick = (e) => {
  const b = e.target.closest("button");
  if (!b) return;
  for (const row of $("runlist").children) row.setAttribute("aria-current", row === b);
  stop();
  showRun(b.dataset.id);
};
/* ---------- run the GA ---------- */
// Show a saved run. Nothing is calculated again.
async function showRun(id) {
  const saved = await get(`/api/runs/${id}`),
    made = { day: DAYS.indexOf(saved.day), pri: priOf(saved) };
  forecast = await getForecast(made.day);
  timetables = {};
  histories = {};
  for (const [name, r] of Object.entries(saved.results)) {
    const scores = [r.not_covered, r.essential_hours, r.unfairness];
    timetables[name] = { plan: r.plan.map(split), scores, fitness: r.fitness };
    histories[name] = r.history;
  }
  S = { ...S, ...made, made, id: saved.id, method: "Plain GA", ev: 0, hr: 2 };
  document.body.classList.remove("waiting");
  state = ALL.map(() => "");
  draw();
}
async function runGA() {
  busy = 1;
  $("form").hidden = true;
  $("work").hidden = false;
  $("new").disabled = $("past").disabled = true;
  $("sweep").classList.add("on");
  $("gen").textContent = "Making 300 possible weeks";
  const found = Object.fromEntries(Object.keys(GAS).map((name) => [name, []]));
  drawCurves(found);

  let id;
  for await (const line of stream("/api/run", {
    day: DAYS[S.day],
    weights: PRI[S.pri].slice(1),
  })) {
    if (line.id) id = line.id;
    else {
      found[line.ga].push([line.tried, line.best, line.average]);
      $("gen").textContent = `Running: ${line.ga}`;
      drawCurves(found);
    }
  }
  await showRun(id);

  busy = 0;
  $("form").hidden = false;
  $("work").hidden = true;
  $("new").disabled = $("past").disabled = false;
  $("sweep").classList.remove("on");
  pop(false);
}
// Draw the best fitness so far, one curve per GA. All curves share the same scale.
function drawCurves(found) {
  const all = Object.values(found).flatMap((history) => history.map(([, best]) => best)),
    lo = Math.min(...all),
    hi = Math.max(...all, lo + 0.001);
  $("curves").innerHTML = Object.entries(found)
    .map(([name, history]) => {
      const points = history.map(
        ([tried, best]) =>
          `${Math.min(tried / 5000, 1) * 330},${60 - (56 * (best - lo)) / (hi - lo)}`,
      );
      return `<p class="${history.length ? "" : "later"}"><span>${name}</span><span>${history.length ? `Best fitness ${history.at(-1)[1].toFixed(3)}` : "Waiting"}</span></p><svg viewBox="0 0 330 64" preserveAspectRatio="none"><path d="M0 63H330" stroke="var(--line)" vector-effect="non-scaling-stroke"/><polyline fill="none" stroke="var(--ink)" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" vector-effect="non-scaling-stroke" points="${points.join(" ")}"/></svg>`;
    })
    .join("");
}
$("make").onclick = () => {
  if (busy) return;
  stop();
  S.area = null;
  auto = false;
  location.hash = "plan";
  scrollTo({ top: 0 });
  go(CX, CY, 0);
  draw();
  runGA();
};

/* ---------- light and dark ---------- */
// The switch shows where it goes: a sun in dark mode, a moon in light mode. The choice is remembered in this browser.
const root = document.documentElement,
  night = matchMedia("(prefers-color-scheme:dark)");
const looks = () => root.dataset.look || root.dataset.theme || (night.matches ? "dark" : "light");
function showLook() {
  const b = $("look"),
    now = looks();
  b.dataset.now = now;
  b.setAttribute(
    "aria-label",
    (b.title = now === "dark" ? "Switch to light mode" : "Switch to dark mode"),
  );
}
try {
  const saved = localStorage.getItem("look");
  if (saved === "light" || saved === "dark") root.dataset.look = saved;
} catch {}
$("look").onclick = () => {
  const next = looks() === "dark" ? "light" : "dark",
    set = () => {
      root.dataset.look = next;
      showLook();
    };
  try {
    localStorage.setItem("look", next);
  } catch {}
  document.startViewTransition ? document.startViewTransition(set) : set();
};
night.addEventListener("change", showLook);
new MutationObserver(showLook).observe(root, { attributeFilter: ["data-theme"] });
showLook();

/* ---------- wiring ---------- */
const GLIDERS = ".seg, #steps"; // the controls with a gliding pill
function view() {
  const h = location.hash.slice(1),
    v = h === "compare" ? "ga" : ["plan", "forecast", "ga", "results"].includes(h) ? h : "plan";
  document.querySelectorAll("main>section").forEach((s) => (s.hidden = s.id !== "v-" + v));
  document
    .querySelectorAll("header nav a")
    .forEach((a) =>
      a.hash === "#" + v
        ? a.setAttribute("aria-current", "page")
        : a.removeAttribute("aria-current"),
    );
  if (v !== "plan") stop();
  for (const box of document.querySelectorAll(GLIDERS)) if (box.closest("main")) box.last = null; // no glide on a new tab
  openMenu(false);
  // Plan and GA share the two pickers, so they move to the page that is open.
  if (v === "plan") {
    $("side").querySelector(".top").append(picker);
    $("side").querySelector(".top").after($("week"));
  } else if (v === "ga") {
    $("gamethod").append(picker);
    $("gaweek").prepend($("week"));
    if (!GAS[S.method]) S.method = "Plain GA";
  }
  draw();
  drawMethods();
  if (v === "plan") {
    measure();
    slide(S.ev * 6 + S.hr, true);
  }
}
const pc = (v) => v + "%";
$("sr").innerHTML = rowsOf(
  [
    ["Hybrid GA with hill climbing", 78],
    ["Hybrid GA with tabu search", 74],
    ["Plain GA", 73.5],
    ["Greedy method", 0],
  ],
  pc,
  100,
);
$("mbf").innerHTML = rowsOf(
  [
    ["Hybrid GA with hill climbing", 0.625],
    ["Hybrid GA with tabu search", 0.623],
    ["Plain GA", 0.622],
    ["Greedy method", 0.533],
  ],
  (v) => v.toFixed(3),
  1,
);
// Average fitness of 20 runs on each test day, from app/optimisation/final_test.py.
const TESTS = {
  "2024-07-11": [0.52916, 0.52999, 0.52876, 0.5],
  "2024-07-29": [0.55161, 0.55272, 0.55255, 0.5],
  "2024-08-19": [0.52666, 0.52753, 0.52627, 0.5],
  "2024-09-06": [0.51794, 0.51902, 0.51741, 0.5],
  "2024-09-25": [0.552167, 0.556024, 0.551966, 0.5],
  "2024-10-18": [0.62025, 0.62361, 0.62138, 0.5],
  "2025-01-23": [0.70443, 0.70569, 0.7016, 0.5],
  "2025-02-24": [0.70216, 0.70747, 0.7069, 0.5],
  "2025-04-21": [0.84264, 0.84358, 0.84281, 0.83333],
  "2025-05-14": [0.67502, 0.68511, 0.68193, 0.5],
};
const COMPARED = [
  ["Plain GA", "--plain"],
  ["Hybrid GA with hill climbing", "--hill"],
  ["Hybrid GA with tabu search", "--tabu"],
  ["Greedy method", "--greedy"],
];
const signed = (v, digits) => (v > 0 ? "+" : v < 0 ? "\u2212" : "") + Math.abs(v).toFixed(digits);
let gains = 0; // 1 shows the gain over the plain GA
function drawMethods() {
  if ($("v-results").hidden) return;
  const methods = gains ? COMPARED.slice(1, 3) : COMPARED,
    f = gains
      ? frame("cchart", -0.004, 0.012, 0.004, "Gain in fitness", (v) => signed(v, 3), 44)
      : frame("cchart", 0, 1, 0.2, "Fitness", (v) => v.toFixed(1), 44),
    R = gains ? f.W - 66 : f.W,
    day = (R - f.L) / 10,
    w = Math.min(gains ? 28 : 20, (day * 0.8) / methods.length - 2);
  $("cview").innerHTML = pressed(["All methods", "Gain over the plain GA"], gains);
  $("csay").textContent = gains
    ? "How much each hybrid GA is above or below the plain GA. These gains are small: about 0.01 at most."
    : "Average fitness on each test day, over 20 runs. Higher is better.";
  $("ckey").innerHTML = methods
    .map(
      ([name, colour]) =>
        `<span><i style="background:var(${colour});box-shadow:inset 0 0 0 1px var(${colour}-edge, transparent)"></i>${name}</span>`,
    )
    .join("");
  // A column with round corners only at its data end. The 1px outline stays inside its size.
  const column = (x, v, colour) => {
    const up = Math.sign(v),
      base = f.y(0) - up / 2,
      end = f.y(v) + up / 2,
      r = Math.min(4, Math.abs(end - base)) * up;
    return `<path fill="var(${colour})" stroke="var(${colour}-edge, var(${colour}))" d="M${x + 0.5} ${base}V${end + r}q0 ${-r} 4 ${-r}h${w - 9}q4 0 4 ${r}V${base}z"/>`;
  };
  f.s.innerHTML =
    f.o +
    Object.entries(TESTS)
      .map(([date, all], i) => {
        const values = gains ? [all[1] - all[0], all[2] - all[0]] : all,
          middle = f.L + day * (i + 0.5),
          start = middle - (methods.length * (w + 2) - 2) / 2,
          [d, month, year] = shortDay(date).split(" "),
          tip = [
            shortDay(date),
            ...values.map((v, m) => `${gains ? signed(v, 4) : v.toFixed(3)} ${methods[m][0]}`),
          ];
        return (
          values.map((v, m) => column(start + m * (w + 2), v, methods[m][1])).join("") +
          `<text x="${middle}" y="${f.B + 20}" text-anchor="middle">${d} ${month}</text><text x="${middle}" y="${f.B + 37}" text-anchor="middle">${year}</text>` +
          `<rect class="hit" rx="6" x="${middle - day / 2}" y="18" width="${day}" height="${f.B - 18}" tabindex="0" role="img" aria-label="${tip.join(", ")}" data-tip="${tip.join("\n")}"/>`
        );
      })
      .join("") +
    (gains
      ? `<line x1="${f.L}" x2="${R}" y1="${f.y(0)}" y2="${f.y(0)}" stroke="var(--ink)" stroke-width="1.5"/><text class="k" stroke="var(--card)" stroke-width="6" paint-order="stroke" x="${R + 8}" y="${f.y(0) + 4}">Plain GA</text>`
      : "");
}
const average = (m) => Object.values(TESTS).reduce((sum, all) => sum + all[m], 0) / 10;
$("ctable").innerHTML =
  `<table><thead><tr><th>Test day</th>${COMPARED.map(([name]) => `<th>${name}</th>`).join("")}</tr></thead><tbody>${Object.entries(
    TESTS,
  )
    .map(
      ([date, all]) =>
        `<tr><th>${shortDay(date)}</th>${all.map((v) => `<td>${v.toFixed(3)}</td>`).join("")}</tr>`,
    )
    .join(
      "",
    )}<tr><th>Average (MBF)</th>${COMPARED.map((_, m) => `<th>${average(m).toFixed(3)}</th>`).join("")}</tr></tbody></table>`;
$("cview").onclick = (e) => {
  const b = e.target.closest("button");
  if (b) {
    gains = +b.dataset.i;
    drawMethods();
    focus(`#cview [data-i="${gains}"]`);
  }
};
// The keyboard shows the same values as the mouse.
$("cchart").addEventListener("focusin", (e) => {
  const { left, width, top } = e.target.getBoundingClientRect();
  if (e.target.matches(":focus-visible")) showTip(e.target.dataset.tip, left + width / 2, top + 60);
});
$("cchart").addEventListener("focusout", () => showTip());
$("steps").onclick = (e) => {
  const b = e.target.closest("button");
  if (b) {
    stepOn = +b.dataset.i;
    drawSteps();
    focus(`#steps [data-i="${stepOn}"]`);
  }
};
const focus = (q) => document.querySelector(q)?.focus({ preventScroll: true });
// Method menu: the button keeps its place, and the list opens from it.
const ABOUT = {
  "Plain GA": "GA on its own",
  "Hybrid GA with hill climbing": "Only accepts improvements",
  "Hybrid GA with tabu search": "Remembers its last moves",
  "Greedy method": "Fills the neediest hour first",
};
let on = 0;
const menu = $("menu"),
  picker = menu.parentElement,
  // The greedy method is not a GA, so the GA page does not offer it.
  choices = () => ($("v-ga").hidden ? NAMES : Object.keys(GAS)),
  mark = (i) => {
    on = (i + choices().length) % choices().length;
    [...menu.children].forEach((l, k) => l.classList.toggle("at", k === on));
    menu.setAttribute("aria-activedescendant", "opt" + on);
  };
function openMenu(yes, back) {
  menu.classList.toggle("open", yes);
  $("method").setAttribute("aria-expanded", yes);
  if (yes) {
    menu.innerHTML = choices()
      .map(
        (n, i) =>
          `<li id="opt${i}" role="option" data-i="${i}" aria-selected="${n === S.method}">${n}<small>${ABOUT[n]}</small><svg viewBox="0 0 16 16" aria-hidden="true"><path d="M3 8.5l3.500 3.500L13 4.500"/></svg></li>`,
      )
      .join("");
    mark(choices().indexOf(S.method));
    menu.focus({ preventScroll: true });
  } else if (back) $("method").focus({ preventScroll: true });
}
const pickPlan = (i) => {
  S.method = choices()[i];
  openMenu(false, true);
  draw();
};
$("method").onclick = () => openMenu(!menu.classList.contains("open"), true);
$("method").onkeydown = (e) => {
  if (e.key === "ArrowDown" || e.key === "ArrowUp") {
    e.preventDefault();
    openMenu(true);
  }
};
menu.onclick = (e) => {
  const l = e.target.closest("li");
  if (l) pickPlan(+l.dataset.i);
};
menu.onpointermove = (e) => {
  const l = e.target.closest("li");
  if (l && +l.dataset.i !== on) mark(+l.dataset.i);
};
menu.onkeydown = (e) => {
  const k = e.key;
  if (k === "ArrowDown") mark(on + 1);
  else if (k === "ArrowUp") mark(on - 1);
  else if (k === "Home") mark(0);
  else if (k === "End") mark(-1);
  else if (k === "Enter" || k === " ") pickPlan(on);
  else if (k === "Escape") {
    e.stopPropagation();
    openMenu(false, true);
  } else if (k === "Tab") return openMenu(false, true);
  else return;
  e.preventDefault();
};
addEventListener("pointerdown", (e) => {
  if (menu.classList.contains("open") && !e.target.closest(".pickm")) openMenu(false);
});
$("week").onclick = (e) => {
  const b = e.target.closest("button");
  if (b) {
    S.week = +b.dataset.i;
    draw();
    focus(`#week [data-i="${S.week}"]`);
  }
};
$("eve2").onclick = (e) => {
  const b = e.target.closest("button");
  if (b) {
    stop();
    setHour(+b.dataset.i * 6 + S.hr);
    focus(`#eve2 [data-i="${S.ev}"]`);
  }
};
$("eve3").onclick = (e) => {
  const b = e.target.closest("button");
  if (b) {
    stop();
    setHour(+b.dataset.i * 6 + S.hr);
    focus(`#eve3 [data-i="${S.ev}"]`);
  }
};
$("info").onclick = (e) => {
  const b = e.target.closest("button");
  if (!b) return;
  if (b.id === "back") return choose(null);
  if (b.dataset.go) {
    stop();
    return setHour(+b.dataset.go);
  }
  choose(+b.dataset.a);
  focus("#back");
};
$("timetable").onclick = (e) => {
  const b = e.target.closest("button");
  if (b) choose(+b.dataset.a, true);
};
$("eve4").onclick = (e) => {
  const b = e.target.closest("button");
  if (b) {
    stop();
    setHour(+b.dataset.i * 6 + S.hr);
    focus(`#eve4 [data-i="${S.ev}"]`);
  }
};
$("cost").onclick = (e) => {
  const b = e.target.closest("button");
  if (b) {
    S.method = b.dataset.n;
    draw();
    focus(`#cost [data-n="${S.method}"]`);
  }
};
addEventListener("hashchange", () => {
  view();
  scrollTo(0, 0);
});
// Move the pill to the chosen option. It glides only when the choice changes, front edge first.
// A diagonal move keeps its size, because a stretched pill would cover the boxes in between.
function glide(box) {
  const chosen = box.querySelector('[aria-pressed="true"], [aria-current]');
  if (!chosen || !box.offsetWidth) return;
  const { offsetLeft: left, offsetTop: top } = chosen,
    index = [...box.children].indexOf(chosen),
    edges = {
      left,
      top,
      right: box.offsetWidth - left - chosen.offsetWidth,
      bottom: box.offsetHeight - top - chosen.offsetHeight,
    },
    old = box.last;
  const still = !old || old.index === index,
    diagonal = !still && left !== old.edges.left && top !== old.edges.top;
  for (const [edge, gap] of Object.entries(edges)) {
    if (gap === old?.edges[edge]) continue;
    let time = "0.38s ease-in-out";
    if (still) time = "0s";
    else if (!diagonal && gap < old.edges[edge]) time = "0.2s ease-out";
    box.style.setProperty("--" + edge, gap + "px");
    box.style.setProperty(`--${edge}-time`, time);
  }
  box.last = { index, edges };
}
for (const box of document.querySelectorAll(GLIDERS)) {
  new MutationObserver(() => glide(box)).observe(box, {
    subtree: true,
    childList: true,
    attributeFilter: ["aria-pressed", "aria-current"],
  });
  new ResizeObserver(() => glide(box)).observe(box);
}
new ResizeObserver(() => timetables && drawEdges()).observe($("steps"));
let sized = 0;
new ResizeObserver(() => {
  const w = innerWidth + "x" + map.clientHeight + "x" + $("dock").offsetHeight;
  if (w === sized) return;
  sized = w;
  if (!$("v-plan").hidden) {
    measure();
    const L = limits(goal.z);
    if (!raf) {
      cam.x = goal.x = clamp(goal.x, L.x);
      cam.y = goal.y = clamp(goal.y, L.y);
      paint();
    }
    slide(S.ev * 6 + S.hr, true);
  }
  drawForecast();
  drawHistory();
  drawMethods();
}).observe(document.body);
view();
const [newest] = await get("/api/runs");
if (newest) showRun(newest.id);
else {
  pop(true);
  runGA();
}
