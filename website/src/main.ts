import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { readPrefs, writePrefs } from "./prefs";
import { Playback, reducedMotion } from "./playback";
import { downloadJson } from "./export";

interface ArmRow { sparsity: string; mmd_dim: string; steps: number; source: string; source_sha256: string }
interface SeedRow { seed: number; diff_joint_minus_dim: string; arms: Record<"control" | "dim" | "joint", ArmRow> }

const PREFS_KEY = "disentangling-sparsity-prefs";
const ARMS = ["control", "dim", "joint"] as const;
const ARM_LABEL = { control: "control, alpha 0", dim: "dim, the paper's kernel", joint: "joint, whole-vector kernel" };

const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;
const $ = <T extends HTMLElement>(sel: string) => document.querySelector<T>(sel)!;

let playback: Playback | undefined;

function claim(data: StudyData, id: string): string {
  return data.claims.find((c) => c.id === id)?.text ?? "";
}

function el<K extends keyof HTMLElementTagNameMap>(tag: K, text?: string, cls?: string): HTMLElementTagNameMap[K] {
  const e = document.createElement(tag);
  if (text !== undefined) e.textContent = text;
  if (cls) e.className = cls;
  return e;
}

const SVG = "http://www.w3.org/2000/svg";
function svg(tag: string, attrs: Record<string, string | number>): SVGElement {
  const e = document.createElementNS(SVG, tag);
  for (const [k, v] of Object.entries(attrs)) e.setAttribute(k, String(v));
  return e;
}

function drawChart(seeds: SeedRow[], selected: number): void {
  const host = $("#chart");
  host.replaceChildren();
  const values = seeds.flatMap((s) => ARMS.map((a) => Number(s.arms[a].sparsity)));
  const lo = Math.min(...values) - 0.006, hi = Math.max(...values) + 0.006;
  const W = 560, rowH = 52, top = 16, left = 72, right = 20, H = top + rowH * seeds.length + 40;
  const x = (v: number) => left + ((v - lo) / (hi - lo)) * (W - left - right);
  const root = svg("svg", { viewBox: `0 0 ${W} ${H}`, role: "img", "aria-label": "Dot chart of test sparsity for seeds 11 to 15; the seed inspector lists each seed's values" });
  seeds.forEach((s, i) => {
    const y = top + rowH * i + rowH / 2;
    const g = svg("g", { class: s.seed === selected ? "row is-selected" : "row" });
    g.append(svg("rect", { x: 0, y: y - rowH / 2 + 4, width: W, height: rowH - 8, rx: 4, class: "row-bg" }));
    const label = svg("text", { x: 8, y: y + 5, class: "seed-label" });
    label.textContent = `seed ${s.seed}`;
    g.append(label);
    g.append(svg("line", { x1: left, x2: W - right, y1: y, y2: y, class: "guide" }));
    g.append(svg("line", { x1: x(Number(s.arms.dim.sparsity)), x2: x(Number(s.arms.joint.sparsity)), y1: y, y2: y, class: "seam" }));
    for (const a of ARMS) g.append(svg("circle", { cx: x(Number(s.arms[a].sparsity)), cy: y, r: a === "control" ? 6 : 7, class: `dot dot-${a}` }));
    root.append(g);
  });
  const axisY = top + rowH * seeds.length + 12;
  root.append(svg("line", { x1: left, x2: W - right, y1: axisY, y2: axisY, class: "axis" }));
  const l = svg("text", { x: left, y: axisY + 22, class: "axis-label" });
  l.textContent = "sparser codes to the right";
  root.append(l);
  host.append(root);
}

function renderCard(data: StudyData, row: SeedRow): void {
  const card = $("#card");
  card.replaceChildren();
  card.append(el("h3", `Seed ${row.seed}: three networks, ${row.arms.dim.steps} training steps each`));
  const wrap = el("div", undefined, "scroll-region");
  wrap.setAttribute("role", "region");
  wrap.setAttribute("aria-label", `Seed ${row.seed} values`);
  wrap.tabIndex = 0;
  const table = el("table");
  const head = el("tr");
  for (const h of ["Arm", "Test Hoyer sparsity", "Dimension-wise MMD to prior"]) head.append(el("th", h));
  table.append(el("thead"));
  table.tHead!.append(head);
  const body = el("tbody");
  for (const a of ARMS) {
    const tr = el("tr", undefined, `arm-${a}`);
    tr.append(el("th", ARM_LABEL[a]), el("td", row.arms[a].sparsity, "num"), el("td", row.arms[a].mmd_dim, "num"));
    body.append(tr);
  }
  table.append(body);
  wrap.append(table);
  card.append(wrap);
  const sealed = data.claims.find((c) => c.id === "C3")!.display_values[1];
  card.append(el("p", `Joint minus dim for this seed: ${row.diff_joint_minus_dim}. The sealed rule asked for a mean difference of at least ${sealed} in magnitude over all seeds, not per seed.`, "compare"));
}

function render(data: StudyData): void {
  const seeds = data.seeds as SeedRow[];
  $("#finding").textContent = `${claim(data, "C1")} ${claim(data, "C2")}`;
  $("#control-line").textContent = claim(data, "C5");
  $("#repro-line").textContent = `${claim(data, "C10")} ${claim(data, "C9")}`;
  $("#ext-line").textContent = `${claim(data, "C2")} ${claim(data, "C3")}`;
  $("#mech-line").textContent = claim(data, "C6");
  $("#setup-line").textContent = `${claim(data, "C12")} ${claim(data, "C9")}`;
  const ev = $("#evidence-list");
  ev.replaceChildren(...["C7", "C8", "C11"].map((id) => el("li", claim(data, id))));

  const prefs = readPrefs(PREFS_KEY, { seed: seeds[0].seed });
  let current = seeds.find((s) => s.seed === prefs.seed) ?? seeds[0];
  const buttons = $("#seed-buttons");
  buttons.replaceChildren();
  const select = (row: SeedRow, save = true) => {
    current = row;
    buttons.querySelectorAll("button").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.seed === String(row.seed))));
    drawChart(seeds, row.seed);
    renderCard(data, row);
    if (save) writePrefs(PREFS_KEY, { seed: row.seed });
  };
  for (const s of seeds) {
    const b = el("button", `Seed ${s.seed}`);
    b.type = "button";
    b.dataset.seed = String(s.seed);
    b.addEventListener("click", () => { playback?.pause(); select(s); });
    buttons.append(b);
  }
  select(current, false);

  const play = $<HTMLButtonElement>("#play"), pause = $<HTMLButtonElement>("#pause"), state = $("#playstate");
  if (reducedMotion.matches) { play.hidden = true; state.textContent = "all seeds shown"; }
  playback = new Playback(seeds.length, 900, (i) => select(seeds[i], false), (s) => {
    state.textContent = s;
    pause.hidden = s !== "playing";
  });
  play.onclick = () => { playback!.reset(); playback!.play(); };
  pause.onclick = () => playback!.pause();

  $("#export").onclick = () => {
    const row = current;
    downloadJson(`disentangling-sparsity-seed-${row.seed}.json`, { kind: "seed card", seed: row.seed, diff_joint_minus_dim: row.diff_joint_minus_dim, arms: row.arms }, data, ["C13", "C14", "C15"]);
  };
}

async function start(): Promise<void> {
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  errorBox.hidden = true;
  try {
    const data = await loadData();
    if (!Array.isArray(data.seeds) || data.seeds.length === 0) throw new Error("no seed rows");
    render(data);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded";
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  }
}

$("#retry").addEventListener("click", () => void start());
void start();
