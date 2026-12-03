"""리포트(한글 파일)용 그래프 3장. 가로축 시간[s], 세로축 속도[RPM], 목표=점선, 실측=실선."""
import csv, glob, os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(BASE, "report"); os.makedirs(OUT, exist_ok=True)
for p in ["/usr/share/fonts/truetype/nanum/NanumGothic.ttf", "/usr/share/fonts/truetype/nanum/NanumGothicBold.ttf"]:
    if os.path.exists(p): fm.fontManager.addfont(p)
plt.rcParams.update({
    "font.family": "NanumGothic", "axes.unicode_minus": False, "font.size": 10,
    "axes.grid": True, "grid.color": "#d0d0d0", "grid.linewidth": 0.6,
    "axes.edgecolor": "#262626", "axes.linewidth": 0.8, "figure.facecolor": "white",
    "xtick.direction": "in", "ytick.direction": "in", "xtick.top": True, "ytick.right": True,
    "legend.edgecolor": "#262626", "legend.fancybox": False, "savefig.dpi": 200, "lines.linewidth": 1.7})
BLUE, ORANGE, GREEN, PINK = "#1f6fd6", "#e8590c", "#2b8a3e", "#c2255c"
TARGET, BAND, WIN = 60.0, (57.0, 63.0), (3.0, 5.0)


def load(no):
    path = glob.glob(os.path.join(BASE, "data", "trials", "trial%s_*.csv" % no))[0]
    rows = list(csv.DictReader(open(path)))
    t = [float(r["time_s"]) for r in rows]
    rpm = [float(r["rpm_avg"]) for r in rows]
    pwm = [(float(r["pwm_l"]) + float(r["pwm_r"])) / 2 for r in rows]
    w = [i for i, x in enumerate(t) if WIN[0] - 1e-9 <= x <= WIN[1] + 1e-9]
    mean = sum(rpm[i] for i in w) / len(w)
    mae = sum(abs(rpm[i] - TARGET) for i in w) / len(w)
    return t, rpm, pwm, mean, mae


def speed_axes(ax, xlabel=True, ylabel=True):
    ax.axhspan(*BAND, color="#e3e3e3", zorder=0)
    ax.axhline(TARGET, color="black", ls="--", lw=1.2, zorder=3)
    ax.set_xlim(0, 5.1); ax.set_ylim(0, 72)
    if xlabel: ax.set_xlabel("시간 [s]")
    if ylabel: ax.set_ylabel("속도 [RPM]")


# 그림 1: 이득을 정한 근거 (미적재, 이득 하나씩 변경)
panels = [("Kp만 변경", [("01", "Kp 0.20", GREEN), ("14", "Kp 0.25 (선정)", BLUE), ("03", "Kp 0.30", PINK)]),
          ("Ki만 변경", [("05", "Ki 0", GREEN), ("14", "Ki 0.000025 (선정)", BLUE), ("07", "Ki 0.0005", PINK)]),
          ("Kd만 변경", [("09", "Kd 1.00", GREEN), ("14", "Kd 1.25 (선정)", BLUE), ("11", "Kd 1.50", PINK)])]
fig, axes = plt.subplots(3, 1, figsize=(7.2, 9.4), sharex=True)
for ax, (title, items) in zip(axes, panels):
    speed_axes(ax, xlabel=ax is axes[-1])
    for no, label, color in items:
        t, rpm, _, _, mae = load(no)
        ax.plot(t, rpm, color=color, label="%s · 평균 오차 %.2f RPM" % (label, mae),
                lw=2.0 if no == "14" else 1.4, zorder=5 if no == "14" else 4)
    ax.plot([], [], color="black", ls="--", lw=1.2, label="목표 60 RPM")
    ax.set_title(title + " (평지·미적재)", fontsize=10.5, loc="left")
    ax.legend(loc="lower right", fontsize=8.5)
fig.tight_layout(); fig.savefig(os.path.join(OUT, "fig1_gain_selection.png")); plt.close(fig)

# 그림 2: 같은 이득, 미적재 vs 적재 (속도 + PWM)
t, r14, p14, m14, _ = load("14"); _, r15, p15, m15, _ = load("15")
fig, (a1, a2) = plt.subplots(2, 1, figsize=(7.2, 6.6), sharex=True, gridspec_kw={"height_ratios": [3, 2]})
speed_axes(a1, xlabel=False)
a1.plot(t, r14, color=BLUE, marker="o", ms=2.8, label="평지·미적재")
a1.plot(t, r15, color=ORANGE, marker="s", ms=2.8, label="평지·적재")
a1.plot([], [], color="black", ls="--", lw=1.2, label="목표 60 RPM")
a1.fill_between([], [], [], color="#e3e3e3", label="목표의 ±5% (57-63 RPM)")
a1.set_title("Kp 0.25, Ki 0.000025, Kd 1.25 · 목표 60 RPM", fontsize=10.5, loc="left")
a1.legend(loc="lower right", fontsize=9)
a2.plot(t, p14, color=BLUE, marker="o", ms=2.8, label="평지·미적재")
a2.plot(t, p15, color=ORANGE, marker="s", ms=2.8, label="평지·적재")
a2.set_xlim(0, 5.1); a2.set_ylim(40, 95); a2.set_xlabel("시간 [s]"); a2.set_ylabel("PWM (좌우 평균)")
a2.legend(loc="lower right", fontsize=9)
fig.tight_layout(); fig.savefig(os.path.join(OUT, "fig2_noload_vs_load.png")); plt.close(fig)

# 그림 3: 다른 이득 조합 6개, 미적재 vs 적재
pairs = [("Kp 0.20", "01", "02"), ("Kp 0.30", "03", "04"), ("Ki 0", "05", "06"),
         ("Ki 0.0005", "07", "08"), ("Kd 1.00", "09", "10"), ("Kd 1.50", "11", "12")]
fig, axes = plt.subplots(3, 2, figsize=(7.2, 8.4), sharex=True, sharey=True)
for i, (ax, (title, nl, ld)) in enumerate(zip(axes.ravel(), pairs)):
    speed_axes(ax, xlabel=i >= 4, ylabel=i % 2 == 0)
    t, a, _, ma, _ = load(nl); _, b, _, mb, _ = load(ld)
    ax.plot(t, a, color=BLUE, lw=1.6, label="미적재")
    ax.plot(t, b, color=ORANGE, lw=1.6, label="적재")
    ax.set_title("%s (나머지는 선정값)" % title, fontsize=10, loc="left")
    ax.text(4.95, 5, "3.0-5.0초 평균\n미적재 %.2f → 적재 %.2f RPM" % (ma, mb), ha="right", va="bottom", fontsize=8.5,
            bbox=dict(facecolor="white", edgecolor="#bbbbbb", lw=0.6))
    if i == 0: ax.legend(loc="center right", fontsize=8.5)
fig.tight_layout(); fig.savefig(os.path.join(OUT, "fig3_other_gains.png")); plt.close(fig)
print("saved to", OUT)
