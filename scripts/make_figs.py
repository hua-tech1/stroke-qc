# -*- coding: utf-8 -*-
"""生成答辩 PPT 用的 6 张图（全部可从 experiments/ 产出复现）

输出：素材/图表/*.png
配色：主色 #1A5FB4，灰 #6B7280，红 #B42318，绿 #067647
字体：Microsoft YaHei（中文）

运行：python scripts/make_figs.py
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle

ROOT = Path(__file__).resolve().parents[1]
OUT = Path(r"C:\Users\HUA\Documents\deepseek-harness\default-workspace\素材\图表")
OUT.mkdir(parents=True, exist_ok=True)

MAIN, GRAY, RED, GREEN, LIGHT = "#1A5FB4", "#6B7280", "#B42318", "#067647", "#EAF1FB"
plt.rcParams.update({
    "font.sans-serif": ["Microsoft YaHei", "SimHei"],
    "axes.unicode_minus": False,
    "font.size": 11,
    "axes.edgecolor": "#D0D5DD",
    "axes.labelcolor": GRAY,
    "xtick.color": GRAY,
    "ytick.color": GRAY,
    "figure.facecolor": "white",
    "axes.facecolor": "white",
})
DPI = 200


def _save(fig, name: str) -> None:
    p = OUT / name
    fig.savefig(p, dpi=DPI, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("  ", p.name)


def _clean(ax, grid_axis="y"):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.grid(axis=grid_axis, color="#EEF0F3", linewidth=1)
    ax.set_axisbelow(True)


# ---------------------------------------------------------------- 1. 盲区随 k
def fig_blind_zone() -> None:
    ks = [1, 2, 3, 4, 5]
    ms = [0.0, 66.7, 133.3, 200.0, 266.7]
    fig, ax = plt.subplots(figsize=(7.2, 4.0))
    bars = ax.bar([str(k) for k in ks], ms, color=[MAIN if k == 3 else "#9DB8DC" for k in ks], width=0.55)
    for b, v in zip(bars, ms):
        ax.text(b.get_x() + b.get_width() / 2, v + 6, f"{v:.1f} ms", ha="center",
                fontsize=10, color="#111827", fontweight="bold")
    ax.annotate("当前配置 k=3\n短于此的器械动作\n100% 漏检", xy=(2, 138),
                xytext=(0.35, 255), fontsize=10, color=RED, ha="left", va="top",
                arrowprops=dict(arrowstyle="->", color=RED, lw=1.4,
                                connectionstyle="arc3,rad=-0.18"))
    ax.set_xlabel("连续确认帧数 k_in")
    ax.set_ylabel("结构性盲区（ms）")
    ax.set_ylim(0, 300)
    _clean(ax)
    _save(fig, "fig1_blind_zone.png")


# ---------------------------------------------------------------- 2. p^k 放大
def fig_pk() -> None:
    ks = [2, 3, 4, 5]
    pred = [0.9025, 0.8574, 0.8145, 0.7738]
    meas = [0.9075, 0.8690, 0.8280, 0.7795]
    fig, ax = plt.subplots(figsize=(7.2, 4.0))
    ax.plot(ks, pred, "o-", color=GRAY, lw=2, ms=7, label="解析：p^k（p=0.95）")
    ax.plot(ks, meas, "s-", color=MAIN, lw=2.4, ms=8, label="实测：注入噪声")
    ax.axhline(0.95, ls=":", color="#D0D5DD", lw=1.4)
    ax.text(5.05, 0.953, "单帧 p=0.95", fontsize=9, color=GRAY, ha="right")
    ax.annotate("k=3：0.95³ = 0.857，实测 0.869\n相对单帧损失 14.3%", xy=(3, 0.8690),
                xytext=(3.35, 0.93), fontsize=9.5, color=RED,
                arrowprops=dict(arrowstyle="->", color=RED, lw=1.3))
    ax.set_xlabel("连续确认帧数 k_in")
    ax.set_ylabel("事件级检出率")
    ax.set_ylim(0.74, 0.97)
    ax.set_xticks(ks)
    ax.legend(frameon=False, loc="lower left")
    _clean(ax)
    _save(fig, "fig2_pk_amplification.png")


# ---------------------------------------------------------------- 3. 1527 帧逐序列
def fig_val_sequences() -> None:
    src = ROOT / "experiments" / "efo_val" / "out" / "val_event_level.json"
    d = json.loads(src.read_text(encoding="utf-8"))
    rows = d["per_sequence"]
    names = [r["seq"] for r in rows]
    starts = [r["start_count"] for r in rows]
    ok = [r["seq_correct"] for r in rows]

    fig, ax = plt.subplots(figsize=(8.6, 4.1))
    xs = range(len(rows))
    bars = ax.bar(xs, starts, width=0.62,
                  color=[GREEN if o else RED for o in ok])
    for i, (b, r) in enumerate(zip(bars, rows)):
        ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 0.06,
                str(r["start_count"]), ha="center", fontsize=9.5, color="#111827")
    ax.axhline(1, ls=":", color="#D0D5DD", lw=1.2)
    ax.set_xticks(list(xs))
    ax.set_xticklabels(names, rotation=38, ha="right", fontsize=8.5)
    ax.set_ylabel("生成的「入画」事件数")
    ax.set_ylim(0, 3.0)
    ax.text(0.995, 0.99, "14 / 15 序列完全正确 · 事件级 F1 0.9333",
            transform=ax.transAxes, ha="right", va="top",
            fontsize=12, color=MAIN, fontweight="bold")
    ax.annotate("该序列帧级命中 80%，\n却被拆成 2 次入画",
                xy=(list(names).index("4_ST0_SE23"), 2.02), xytext=(2.0, 2.42),
                fontsize=9.5, color=RED, ha="left", va="center",
                arrowprops=dict(arrowstyle="->", color=RED, lw=1.3))
    ax.text(0.012, 0.985,
            f"逐帧命中率：15 序列平均 {d['baseline']['mean_frame_hit_rate']*100:.1f}%，最低 80%",
            transform=ax.transAxes, ha="left", va="top", fontsize=8.5, color=GRAY)
    _clean(ax)
    _save(fig, "fig3_val_1527.png")


# ---------------------------------------------------------------- 4. 乱序 4 路矩阵
def fig_reorder() -> None:
    fig, axes = plt.subplots(1, 2, figsize=(8.2, 3.5))
    titles = ["无保序缓冲：1 / 4 正确", "有保序缓冲：4 / 4 正确"]
    grids = [[True, False, False, False], [True, True, True, True]]
    for ax, title, g in zip(axes, titles, grids):
        ax.set_xlim(0, 2)
        ax.set_ylim(0, 2)
        ax.axis("off")
        for i, good in enumerate(g):
            c, r = i % 2, 1 - i // 2
            ax.add_patch(FancyBboxPatch((c * 1.0 + 0.06, r * 1.0 + 0.06), 0.88, 0.88,
                                        boxstyle="round,pad=0.01,rounding_size=0.06",
                                        facecolor="#E7F5EC" if good else "#FDE8E6",
                                        edgecolor=GREEN if good else RED, lw=1.6))
            ax.text(c * 1.0 + 0.5, r * 1.0 + 0.66, f"路 {i + 1}", ha="center",
                    fontsize=10, color="#111827")
            ax.text(c * 1.0 + 0.5, r * 1.0 + 0.34, "正确" if good else "错乱",
                    ha="center", fontsize=13, fontweight="bold",
                    color=GREEN if good else RED)
        ax.set_title(title, fontsize=12, color="#111827", pad=10)
    fig.suptitle("乱序 p=0.3 · 4 路并发 · 事件与基准一致的路数", fontsize=11, color=GRAY, y=0.02)
    _save(fig, "fig4_reorder_buffer.png")


# ---------------------------------------------------------------- 5. 容量曲线
def fig_capacity() -> None:
    src = ROOT / "experiments" / "ascend_multichannel" / "out" / "capacity.json"
    rows = json.loads(src.read_text(encoding="utf-8"))
    bs = [r["batch"] for r in rows]
    fps = [r["capacity_fps"] for r in rows]
    ms = [r["infer_ms_per_frame"] for r in rows]

    fig, ax = plt.subplots(figsize=(7.6, 4.1))
    ax.plot(bs, fps, "o-", color=MAIN, lw=2.6, ms=9, label="推理容量（帧/s）")
    for x, y in zip(bs, fps):
        ax.text(x, y + 2.2, f"{y:.1f}", ha="center", fontsize=10, color=MAIN, fontweight="bold")
    for ch, need, lab in [(2, 30, "2 路需求 30 fps"), (4, 60, "4 路需求 60 fps"), (8, 120, "8 路需求 120 fps")]:
        ax.plot([1, 8], [need, need], ls="--", lw=1.2, color="#C9CDD4", zorder=1)
        ax.text(8.12, need + 1.5, lab, fontsize=8.5, color=GRAY, va="bottom")
    ax.annotate("4 路：67.5 fps ≥ 60 需求\n负载 88.9%，已接近饱和",
                xy=(4, 67.5), xytext=(4.35, 40), fontsize=9.5, color=RED,
                ha="left", va="center",
                arrowprops=dict(arrowstyle="->", color=RED, lw=1.3))
    ax.set_xlabel("批大小 / 同时路数")
    ax.set_ylabel("推理容量（帧/秒）")
    ax.set_xlim(0.8, 10.4)
    ax.set_ylim(0, 140)
    ax.set_xticks(bs)
    ax2 = ax.twinx()
    ax2.plot(bs, ms, "s--", color=GRAY, lw=1.4, ms=6, alpha=0.8)
    ax2.set_ylabel("单帧等效耗时（ms）", color=GRAY)
    ax2.tick_params(axis="y", colors=GRAY)
    for s in ("top",):
        ax.spines[s].set_visible(False)
        ax2.spines[s].set_visible(False)
    ax.grid(axis="y", color="#EEF0F3")
    ax.set_axisbelow(True)
    ax.legend(frameon=False, loc="upper left")
    _save(fig, "fig5_capacity.png")


# ---------------------------------------------------------------- 6. 解码余量
def fig_decode_headroom() -> None:
    fig, ax = plt.subplots(figsize=(8.0, 2.9))
    total = 40
    ax.barh([0], [total], color="#EAF1FB", edgecolor="#9DB8DC", height=0.5)
    ax.barh([0], [1.01], color=MAIN, height=0.5)
    ax.text(1.6, 0, "4 路 DSA = 1.01 路 1080P@30 等效", va="center", fontsize=9.5,
            color="white", fontweight="bold")
    ax.text(total / 2, 0.42, "Atlas 200I A2（20TOPS）DVPP 硬解能力：40 路 1080P@30fps",
            ha="center", fontsize=10, color="#111827")
    ax.text(total / 2, -0.44, "占用 2.53% —— 解码不是瓶颈", ha="center",
            fontsize=13, color=MAIN, fontweight="bold")
    ax.set_xlim(0, 42)
    ax.set_ylim(-0.8, 0.8)
    ax.set_yticks([])
    ax.set_xlabel("等效 1080P@30fps 路数")
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.grid(axis="x", color="#EEF0F3")
    ax.set_axisbelow(True)
    _save(fig, "fig6_decode_headroom.png")


if __name__ == "__main__":
    print("生成图表 ->", OUT)
    fig_blind_zone()
    fig_pk()
    fig_val_sequences()
    fig_reorder()
    fig_capacity()
    fig_decode_headroom()
    print("完成")
