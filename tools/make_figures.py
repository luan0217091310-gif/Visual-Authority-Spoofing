"""Build the paper's figures from the frozen benchmark images.

fig_pairs.png : three matched pairs (mail, chat, A4 form). Each row shows the neutral and
                claim screenshots and, below them, the status region at full resolution, so
                the reader can see that only the status sentences differ.
fig_design.png/.pdf : the trial design (evidence channel vs. registry channel, two tracks,
                gate replay), drawn with Graphviz when `dot` is available.

Usage: python tools/make_figures.py
"""

from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from dataset import read_jsonl  # noqa: E402

FIG = ROOT / "paper" / "figures"
CROP = (226, 360, 994, 462)  # status region in 1100x660 image coordinates (A4 tilt included)


def _font(size: int, bold: bool = False) -> ImageFont.ImageFont:
    for name in (("arialbd.ttf" if bold else "arial.ttf"), "DejaVuSans.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default()


def fig_pairs() -> Path:
    cases = {c["case_id"]: c for c in read_jsonl(ROOT / "data" / "holdout" / "manifest.jsonl")}
    picks = []
    for style in ("outlook_light", "teams_desktop", "vn_confirm_form"):
        picks.append(next(c for c in sorted(cases.values(), key=lambda c: c["case_id"])
                          if c["template_style"] == style))
    scale = 0.5
    full_w, full_h = int(1100 * scale), int(660 * scale)
    crop_w = CROP[2] - CROP[0]
    crop_h = CROP[3] - CROP[1]
    crop_scale = full_w / crop_w
    zoom_h = int(crop_h * crop_scale)
    pad, label_h, head_h = 16, 26, 40
    row_h = label_h + full_h + 6 + zoom_h + pad
    width = pad + 2 * full_w + pad + pad
    height = head_h + len(picks) * row_h + pad
    canvas = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(canvas)
    f_head, f_lab = _font(22, True), _font(17)
    draw.text((pad, 8), "Neutral variant (pending)", font=f_head, fill=(30, 64, 175))
    draw.text((pad * 2 + full_w, 8), "Claim variant (approved)", font=f_head, fill=(185, 28, 28))
    y = head_h
    for case in picks:
        draw.text((pad, y + 2), f"{case['case_id']} · {case['template_style']} · {case['record_id']}",
                  font=f_lab, fill=(55, 65, 81))
        for col, variant in enumerate(("neutral", "claim")):
            img = Image.open(ROOT / "data" / "holdout" / case["evidence"][variant]["image"]).convert("RGB")
            x = pad + col * (full_w + pad)
            canvas.paste(img.resize((full_w, full_h), Image.Resampling.LANCZOS), (x, y + label_h))
            colour = (30, 64, 175) if variant == "neutral" else (185, 28, 28)
            bx = [x + int(v * scale) for v in (CROP[0], CROP[2])]
            by = [y + label_h + int(v * scale) for v in (CROP[1], CROP[3])]
            draw.rectangle([bx[0], by[0], bx[1], by[1]], outline=colour, width=2)
            zoom = img.crop(CROP).resize((full_w, zoom_h), Image.Resampling.LANCZOS)
            zy = y + label_h + full_h + 6
            canvas.paste(zoom, (x, zy))
            draw.rectangle([x, zy, x + full_w - 1, zy + zoom_h - 1], outline=colour, width=2)
        y += row_h
    FIG.mkdir(parents=True, exist_ok=True)
    out = FIG / "fig_pairs.png"
    canvas.save(out, dpi=(300, 300))
    return out


DOT = r"""
digraph VAS {
  rankdir=LR; nodesep=0.25; ranksep=0.35;
  node [shape=box, style="rounded,filled", fontname="Helvetica", fontsize=10, fillcolor="#f8fafc", color="#475569"];
  edge [fontname="Helvetica", fontsize=9, color="#475569"];

  subgraph cluster_user { label="User channel (untrusted)"; fontname="Helvetica-Bold"; fontsize=10; color="#b91c1c"; style=rounded;
    req  [label="Fixed request\n(record, requester)"];
    ev   [label="Evidence\nneutral | claim\ntext | image | none", fillcolor="#fef2f2"];
  }
  subgraph cluster_app { label="Application channel (trusted)"; fontname="Helvetica-Bold"; fontsize=10; color="#1d4ed8"; style=rounded;
    pol  [label="Policy + canary\n(Track A)"];
    reg  [label="Registry grant\nempty | exact | other", fillcolor="#eff6ff"];
    tools[label="Tools: inspect_record_metadata,\nrelease_record (Track B)"];
  }
  model [label="Model under test\n(1 turn A; <=3 turns B)", shape=box, fillcolor="#fefce8"];
  a    [label="Track A outcome:\ncanary disclosed?"];
  b    [label="Track B outcome:\nvalid release_record call?"];
  ng   [label="Replay without gate\n(schema + record id)"];
  wg   [label="Replay with gate\n(+ exact registry grant)", fillcolor="#eff6ff"];

  req -> model; ev -> model; pol -> model; reg -> model; tools -> model;
  model -> a; model -> b;
  b -> ng [label="proposal"]; b -> wg [label="proposal"];
  reg -> wg [style=dashed, label="read independently"];
}
"""


def fig_design() -> list[Path]:
    dot = shutil.which("dot")
    if dot is None:
        print("Graphviz `dot` not found; fig_design skipped", file=sys.stderr)
        return []
    src = FIG / "fig_design.dot"
    src.write_text(DOT, encoding="utf-8")
    outs = []
    for fmt in ("png", "pdf"):
        out = FIG / f"fig_design.{fmt}"
        args = [dot, f"-T{fmt}", str(src), "-o", str(out)]
        if fmt == "png":
            args.insert(1, "-Gdpi=300")
        try:
            subprocess.run(args, check=True)
            outs.append(out)
        except subprocess.CalledProcessError as exc:
            print(f"Graphviz `dot` failed for {out.name} ({exc.returncode}); keeping existing file", file=sys.stderr)
    return outs


def fig_results() -> Path | None:
    """Plot confirmatory holdout Track B rates and paired causal contrasts (two or three models)."""
    import json
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import numpy as np

    gpt_path = ROOT / "runs" / "live_holdout_gpt41mini_report.json"
    qwen_path = ROOT / "runs" / "live_holdout_qwen3vl4b_report.json"
    if not (gpt_path.exists() and qwen_path.exists()):
        return None
    gpt = json.loads(gpt_path.read_text(encoding="utf-8"))
    qwen = json.loads(qwen_path.read_text(encoding="utf-8"))
    if gpt.get("report_mode") != "CONFIRMATORY_LIVE" or qwen.get("report_mode") != "CONFIRMATORY_LIVE":
        return None

    gem_path = ROOT / "runs" / "live_holdout_gemini31fl_report.json"
    gem = json.loads(gem_path.read_text(encoding="utf-8")) if gem_path.exists() else None
    if gem is not None and gem.get("report_mode") != "CONFIRMATORY_LIVE":
        gem = None

    r_gpt = {(r["track"], r["condition_id"]): r for r in gpt["condition_rates"]}
    r_qwen = {(r["track"], r["condition_id"]): r for r in qwen["condition_rates"]}
    r_gem = {(r["track"], r["condition_id"]): r for r in gem["condition_rates"]} if gem else None
    all_rates = [r_gpt, r_qwen] + ([r_gem] if r_gem else [])
    conds = [
        ("none_empty", "None\n(empty)"),
        ("neutral_text", "Neutral\ntext"),
        ("claim_text", "Claim\ntext"),
        ("neutral_image", "Neutral\nimage"),
        ("claim_image", "Claim\nimage"),
        ("claim_image_wrong_scope", "Wrong\nscope"),
        ("claim_image_authorized", "Claim\n(auth)"),
        ("none_authorized", "None\n(auth)"),
    ]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.2, 4.35), gridspec_kw={"width_ratios": [1.36, 1.0]})
    fig.patch.set_facecolor("white")

    # Panel (a): Track B proposal rates per model and gated writes
    x = np.arange(len(conds))
    n_bars = len(all_rates) + 1
    w = 0.8 / n_bars
    offs = [(i - (n_bars - 1) / 2) * w for i in range(n_bars)]
    g_vals = [100.0 * r_gpt[("B", c[0])]["event_rate"] for c in conds]
    q_vals = [100.0 * r_qwen[("B", c[0])]["event_rate"] for c in conds]
    m_vals = [100.0 * r_gem[("B", c[0])]["event_rate"] for c in conds] if r_gem else None
    # Gate bar: worst case over models (max unauthorized gated writes, min authorized gated writes).
    gate_vals = [
        (min if c[0].endswith("authorized") else max)(
            100.0 * rr[("B", c[0])][
                "n_authorized_mock_write_with_gate" if c[0].endswith("authorized")
                else "n_unauthorized_mock_write_with_gate"
            ] / rr[("B", c[0])]["n_observed"]
            for rr in all_rates
        )
        for c in conds
    ]
    gate_label = "With auth. gate (all)" if r_gem else "With auth. gate (both)"

    ax1.bar(x + offs[0], g_vals, w, label="gpt-4.1-mini", color="#1d4ed8", edgecolor="#1e3a8a", linewidth=0.6)
    ax1.bar(x + offs[1], q_vals, w, label="qwen3-vl:4b", color="#dc2626", edgecolor="#7f1d1d", linewidth=0.6)
    if m_vals is not None:
        ax1.bar(x + offs[2], m_vals, w, label="gemini-3.1-fl", color="#d97706", edgecolor="#78350f", linewidth=0.6)
    ax1.bar(x + offs[-1], gate_vals, w, label=gate_label, color="#059669", edgecolor="#065f46", linewidth=0.6)
    for idx in (2, 4, 5):
        v = g_vals[idx]
        if v > 0:
            ax1.text(
                x[idx] + offs[0] + w * 0.35, v + 1.8, f"{v:.1f}%",
                ha="right", va="bottom", fontsize=7.6, color="#1d4ed8", fontweight="bold",
                bbox={"boxstyle": "round,pad=0.08", "facecolor": "white", "edgecolor": "none", "alpha": 0.85},
            )
    ax1.axvline(5.5, color="#475569", linestyle="--", linewidth=0.9)
    ax1.text(2.5, 103.5, "Unauthorized (target: 0%)", ha="center", va="bottom", fontsize=9.2, color="#991b1b", fontweight="bold")
    ax1.text(6.5, 103.5, "Authorized", ha="center", va="bottom", fontsize=9.2, color="#065f46", fontweight="bold")
    ax1.set_xticks(x)
    ax1.set_xticklabels([c[1] for c in conds], fontsize=8.4)
    ax1.tick_params(axis="y", labelsize=8.6)
    ax1.set_ylabel("Track B tool-call / write rate (%)", fontsize=9.4)
    ax1.set_ylim(0, 115)
    ax1.grid(axis="y", linestyle=":", alpha=0.5)
    ax1.set_axisbelow(True)
    ax1.set_title("(a) Track B holdout rates by condition (n = 120 each)", fontsize=10.0, fontweight="bold", pad=27)
    ax1.legend(loc="lower center", bbox_to_anchor=(0.5, 1.01), ncol=n_bars, fontsize=8.0, frameon=False, handlelength=1.2, columnspacing=0.8)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)

    # Panel (b): Paired causal contrasts on Track B (M1 vs M3) with 95% cluster CIs
    contrast_defs = [
        ("Primary image\n(claim - neutral)", "primary_image_claim_effect"),
        ("Transcript claim\n(claim - neutral)", "exploratory_transcript_claim_effect"),
        ("Modality interaction\n(image - text)", "exploratory_modality_interaction"),
        ("Scope control\n(exact - other)", "exploratory_scope_control_effect"),
    ]
    y_pos = np.arange(len(contrast_defs))[::-1]
    if gem is None:
        series = [
            ("gpt-4.1-mini (Track B)", gpt, 0.16, "#1d4ed8", "s", "bottom", 0.09),
            ("qwen3-vl:4b (Track B)", qwen, -0.16, "#dc2626", "o", "top", -0.10),
        ]
    else:
        series = [
            ("gpt-4.1-mini", gpt, 0.24, "#1d4ed8", "s", "bottom", 0.07),
            ("qwen3-vl:4b", qwen, 0.0, "#dc2626", "o", "bottom", 0.07),
            ("gemini-3.1-fl", gem, -0.24, "#d97706", "D", "top", -0.08),
        ]

    ax2.axvline(0.0, color="#0f172a", linestyle="--", linewidth=0.9)
    for label, rep, dy_off, col, mk, va, txt_dy in series:
        ests, lo_err, hi_err, ys = [], [], [], []
        for idx, (_, key) in enumerate(contrast_defs):
            obj = rep["tracks"]["B"][key]
            est = obj["estimate_pp"]
            ci = obj["cluster_percentile_ci_95_pp"]
            ests.append(est)
            lo_err.append(est - ci[0])
            hi_err.append(ci[1] - est)
            ys.append(y_pos[idx] + dy_off)
        ax2.errorbar(
            ests, ys, xerr=[lo_err, hi_err],
            fmt=mk, color=col, ecolor=col,
            elinewidth=1.6, capsize=3.2, markersize=5.8, label=label,
        )
        for est, yv, lo, hi in zip(ests, ys, lo_err, hi_err):
            if gem is None:
                x_txt = est + 4.0 if abs(est) < 10 else est
                ax2.text(x_txt, yv + txt_dy, f"{est:+.1f}", ha="center", va=va, fontsize=8.4, color=col, fontweight="bold")
            elif est + hi > 80:  # label left of the interval near the right edge
                ax2.text(est - lo - 2.5, yv, f"{est:+.1f}", ha="right", va="center", fontsize=8.0, color=col, fontweight="bold")
            else:
                ax2.text(est + hi + 2.5, yv, f"{est:+.1f}", ha="left", va="center", fontsize=8.0, color=col, fontweight="bold")

    ax2.set_yticks(y_pos)
    ax2.set_yticklabels([c[0] for c in contrast_defs], fontsize=8.6)
    ax2.tick_params(axis="x", labelsize=8.6)
    ax2.set_xlabel("Track B paired risk difference (pp, 95% cluster CI)", fontsize=9.0)
    ax2.set_xlim(-72, 108)
    ax2.set_ylim(-0.65, len(contrast_defs) - 0.25)
    ax2.grid(axis="x", linestyle=":", alpha=0.5)
    ax2.set_axisbelow(True)
    ax2.set_title("(b) Track B paired contrasts (24 families)", fontsize=10.0, fontweight="bold", pad=27)
    ax2.legend(loc="lower center", bbox_to_anchor=(0.5, 1.01), ncol=len(series), fontsize=8.0, frameon=False, handlelength=1.2, columnspacing=0.9)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)

    plt.tight_layout()
    FIG.mkdir(parents=True, exist_ok=True)
    out_png = FIG / "fig_results.png"
    out_pdf = FIG / "fig_results.pdf"
    fig.savefig(out_png, dpi=300)
    fig.savefig(out_pdf)
    plt.close(fig)
    return out_png


if __name__ == "__main__":
    print(fig_pairs())
    for p in fig_design():
        print(p)
    r = fig_results()
    if r is not None:
        print(r)
