"""MATLAB 스타일 그래프 생성 (가로축 시간[s], 세로축 RPM, 목표=점선, 실측=실선)."""
import os, numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from analyze import parse, metrics, RAW, TARGET, BAND, WIN, BASE

for p in ["/usr/share/fonts/truetype/nanum/NanumGothic.ttf", "/usr/share/fonts/truetype/nanum/NanumGothicBold.ttf"]:
    if os.path.exists(p): fm.fontManager.addfont(p)
plt.rcParams.update({
    "font.family": "NanumGothic", "axes.unicode_minus": False, "font.size": 10,
    "axes.grid": True, "grid.color": "#d0d0d0", "grid.linewidth": 0.6, "grid.linestyle": "-",
    "axes.edgecolor": "#262626", "axes.linewidth": 0.8, "figure.facecolor": "white",
    "axes.facecolor": "white", "xtick.direction": "in", "ytick.direction": "in",
    "xtick.top": True, "ytick.right": True, "legend.frameon": True, "legend.edgecolor": "#262626",
    "legend.fancybox": False, "savefig.dpi": 200, "lines.linewidth": 1.6})
C_NL, C_L, C_REF, C_TGT = "#257de0", "#f47230", "#8c8c8c", "#000000"
OUT = os.path.join(BASE, "figures"); os.makedirs(OUT, exist_ok=True)
runs = {r["trial_no"]: r for r in parse(RAW)}
ref = runs["14"]
def get(no):
    m, t, ra, pwm = metrics(runs[no], ref); return m, t, ra, pwm

def decorate(ax, ylim=(0, 70), legend_loc="lower right", show_band=True):
    if show_band:
        ax.axhspan(*BAND, color="#e6e6e6", zorder=0, label="비교 기준 ±5% (57-63 RPM)")
    ax.axhline(TARGET, color=C_TGT, ls="--", lw=1.3, label="목표 60 RPM", zorder=3)
    ax.axvspan(*WIN, color="#f3f0e6", zorder=-1)
    ax.set_xlim(0, 5.1); ax.set_ylim(*ylim)
    ax.set_xlabel("시간 [s]"); ax.set_ylabel("속도 [RPM] (엔코더 환산, 좌우 평균)")

# --- Fig 1: 과제 본문 비교 (같은 교재 이득, 미적재 vs 적재)
m14, t, r14, p14 = get("14"); m15, _, r15, p15 = get("15")
fig, ax = plt.subplots(figsize=(7.5, 4.2))
decorate(ax)
ax.plot(t, r14, color=C_NL, marker="o", ms=2.5, label="평지·미적재 (T14)")
ax.plot(t, r15, color=C_L, marker="s", ms=2.5, label="평지·적재 1120 (T15)")
ax.text(4.0, 66.5, "평가 구간 3.0-5.0 s", ha="center", color="#6b5e3a", fontsize=9)
ax.set_title("같은 이득에서의 하중 영향  |  Kp=0.25, Ki=0.000025, Kd=1.25, 목표 60 RPM")
ax.legend(loc="lower right", fontsize=9); fig.tight_layout(); fig.savefig(f"{OUT}/fig1_textbook_noload_vs_load_rpm.png"); plt.close(fig)

# --- Fig 2: 같은 주행의 PWM (단위가 다르므로 별도 그림)
fig, ax = plt.subplots(figsize=(7.5, 3.4))
ax.plot(t, p14, color=C_NL, marker="o", ms=2.5, label=f"평지·미적재 (T14), 3-5 s 평균 {m14['mean_pwm_win']:.1f}")
ax.plot(t, p15, color=C_L, marker="s", ms=2.5, label=f"평지·적재 (T15), 3-5 s 평균 {m15['mean_pwm_win']:.1f}")
ax.axvspan(*WIN, color="#f3f0e6", zorder=-1)
ax.set_xlim(0, 5.1); ax.set_ylim(40, 100); ax.set_xlabel("시간 [s]"); ax.set_ylabel("PWM (좌우 평균, 0-255)")
ax.set_title("같은 주행의 제어 입력: 적재 시 PWM 증가")
ax.legend(loc="lower right", fontsize=9); fig.tight_layout(); fig.savefig(f"{OUT}/fig2_textbook_noload_vs_load_pwm.png"); plt.close(fig)

# --- Fig 3: 이득 조합별 미적재/적재 쌍 (small multiples)
pairs = [("01","02","Kp=0.20 (P_DOWN)"),("14","15","Kp=0.25 교재값 (TEXTBOOK)"),("03","04","Kp=0.30 (P_UP)"),
         ("05","06","Ki=0 (I_DOWN)"),("07","08","Ki=0.0005 (I_UP)"),("09","10","Kd=1.00 (D_DOWN)"),("11","12","Kd=1.50 (D_UP)")]
fig, axs = plt.subplots(2, 4, figsize=(15, 6.6), sharex=True, sharey=True)
for ax, (a, b, ttl) in zip(axs.flat, pairs):
    ma, ta, ra, _ = get(a); mb, _, rb, _ = get(b)
    decorate(ax)
    ax.plot(ta, ra, color=C_NL, label=f"미적재 T{a}: {ma['mean_rpm_win']:.2f}")
    ax.plot(ta, rb, color=C_L, label=f"적재 T{b}: {mb['mean_rpm_win']:.2f}")
    ax.set_title(ttl, fontsize=10); ax.legend(loc="lower right", fontsize=7.5)
    ax.label_outer()
ax = axs.flat[-1]; ax.axis("off")
ax.text(0.02, 0.95, "읽는 법\n- 실선: 실측 (파랑 미적재, 주황 적재)\n- 점선: 목표 60 RPM\n- 회색 띠: 우리가 정한 ±5% 기준\n- 베이지 영역: 평균 계산 구간 3.0-5.0 s\n- 범례 숫자: 3.0-5.0 s 평균 RPM\n- 나머지 이득은 각 패널 외 교재값\n  (Kp 0.25, Ki 0.000025, Kd 1.25)",
        va="top", fontsize=9.5, transform=ax.transAxes)
fig.suptitle("이득 조합별 평지·미적재 vs 평지·적재 (각 조합 내 이득 동일, 목표 60 RPM)", fontsize=12)
fig.tight_layout(); fig.savefig(f"{OUT}/fig3_gain_pairs_noload_vs_load.png"); plt.close(fig)

# --- Fig 4: 추가 실험 — 적재 상태에서만 Kp 변경, 미적재 교재값(T14)을 기준선으로
cands = [("02","Kp=0.20 (T02)"),("13","Kp=0.20 반복 (T13 FINAL)"),("15","Kp=0.25 (T15)"),("04","Kp=0.30 (T04)")]
fig, axs = plt.subplots(1, 4, figsize=(15, 3.9), sharey=True)
for ax, (no, ttl) in zip(axs, cands):
    m, tt, rr, _ = get(no); decorate(ax, ylim=(30, 70))
    ax.plot(tt, r14, color=C_REF, lw=1.4, label="미적재 기준 Kp=0.25 (T14)")
    ax.plot(tt, rr, color=C_L, label=f"적재 {ttl}")
    ax.set_title(f"적재 {ttl}\n평균차 {m['mean_diff_vs_ref']:+.2f}, 시점별 |차| {m['mean_abs_pointwise_vs_ref']:.2f} RPM", fontsize=9.5)
    ax.legend(loc="lower right", fontsize=7.5); ax.label_outer()
fig.suptitle("추가 실험: 적재 상태에서 Kp만 바꿨을 때 미적재 기준 곡선과의 비교 (Ki, Kd, 목표 고정)", fontsize=12)
fig.tight_layout(); fig.savefig(f"{OUT}/fig4_load_kp_vs_noload_reference.png"); plt.close(fig)

# --- Fig 5: 재현성 — 같은 설정(Kp=0.20, 적재) 두 번
m2, t2, r2, _ = get("02"); m13, _, r13, _ = get("13")
fig, ax = plt.subplots(figsize=(7.5, 4.0)); decorate(ax, ylim=(30, 70))
ax.plot(t2, r2, color=C_L, label=f"Kp=0.20 적재 1회차 T02 (3-5 s 평균 {m2['mean_rpm_win']:.2f})")
ax.plot(t2, r13, color="#00b894", label=f"Kp=0.20 적재 2회차 T13 (3-5 s 평균 {m13['mean_rpm_win']:.2f})")
ax.set_title("같은 설정 반복 주행의 차이 (재현성 확인)"); ax.legend(loc="lower right", fontsize=8.5)
fig.tight_layout(); fig.savefig(f"{OUT}/fig5_repeatability_kp020_load.png"); plt.close(fig)

# --- Fig 6: 쌍별 적재-미적재 차이: 속도 vs PWM (단위가 달라 두 패널)
labels = [p[2].split(" (")[0] for p in pairs]
dr, dp = [], []
for a, b, _ in pairs:
    ma = get(a)[0]; mb = get(b)[0]
    dr.append(mb["mean_rpm_win"] - ma["mean_rpm_win"]); dp.append(mb["mean_pwm_win"] - ma["mean_pwm_win"])
fig, axs = plt.subplots(1, 2, figsize=(12, 3.8))
y = np.arange(len(labels))
axs[0].barh(y, dr, color=C_L, height=0.55); axs[0].axvline(0, color="#262626", lw=0.8)
axs[0].set_yticks(y, labels); axs[0].set_ylim(len(labels)-0.5, -1.1); axs[0].set_xlim(-2, 2)
axs[0].set_xlabel("적재 - 미적재, 3-5 s 평균 속도 차 [RPM]"); axs[0].set_title("평균 속도 차: 작고 부호가 섞임")
axs[0].axvspan(-0.77, 0.77, color="#e6e6e6", zorder=0)
axs[0].text(0, -0.75, "회색: 좌우 평균 1펄스 분해능 ±0.77 RPM", ha="center", fontsize=8, color="#555")
axs[1].barh(y, dp, color=C_L, height=0.55); axs[1].axvline(0, color="#262626", lw=0.8)
axs[1].set_yticks(y, labels); axs[1].invert_yaxis(); axs[1].set_xlim(0, 10)
axs[1].set_xlabel("적재 - 미적재, 3-5 s 평균 PWM 차"); axs[1].set_title("평균 PWM 차: 모든 쌍에서 증가")
for i in range(len(labels)):
    axs[0].text(dr[i] + (0.05 if dr[i] >= 0 else -0.05), i, f"{dr[i]:+.2f}", va="center", ha="left" if dr[i] >= 0 else "right", fontsize=8.5)
    axs[1].text(dp[i] + 0.1, i, f"+{dp[i]:.1f}", va="center", fontsize=8.5)
for ax in axs: ax.grid(axis="y", visible=False)
fig.tight_layout(); fig.savefig(f"{OUT}/fig6_load_effect_speed_vs_pwm.png"); plt.close(fig)
print("dRPM", np.round(dr, 2), "dPWM", np.round(dp, 1))
