"""HBE-SmartCar PID 속도 제어 시리얼 로그 분석.
- 완전한 블록(#RUN 전체 헤더 + time_ms 헤더 + 데이터 + #DONE + #TRIAL)만 사용
- 조각난 꼬리(중복/이전 시도) 행은 버림
RPM = 펄스/0.1s / 390 * 60  (좌우 평균)
"""
import re, sys, os, csv, json
import numpy as np

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(BASE, "data", "serial_log_raw.txt")
PPR, DT, TARGET = 390, 0.1, 60.0
BAND = (57.0, 63.0)
WIN = (3.0, 5.0)           # 정상 구간 평가 창 (양 끝 포함, 0.1 s 샘플)
WHEEL_D = 0.10             # 가정 바깥지름 [m]

def rpm(p): return np.asarray(p, float) / DT / PPR * 60.0
def mps(r): return r / 60.0 * np.pi * WHEEL_D

def parse(path):
    lines = [l.strip() for l in open(path, encoding="utf-8")]
    runs, i = [], 0
    hdr_re = re.compile(r"^#RUN,(\d+),([\d.]+),([\d.]+),([\d.]+),([\d.]+),([\d.]+),(\d+),(\d+),(\d+)$")
    while i < len(lines):
        m = hdr_re.match(lines[i])
        if m and i + 1 < len(lines) and lines[i+1].startswith("time_ms"):
            rows, j = [], i + 2
            while j < len(lines) and lines[j] != "#DONE":
                if re.match(r"^\d+,\d+,\d+,\d+,\d+$", lines[j]):
                    rows.append([int(x) for x in lines[j].split(",")])
                j += 1
            k = j + 1
            while k < len(lines) and not lines[k].startswith("#TRIAL"):
                k += 1
            trial = lines[k].split(",") if k < len(lines) else None
            g = m.groups()
            runs.append(dict(trial_no=trial[1], tag=trial[2], load=trial[3], load_val=trial[4],
                             target=float(g[1]), kp=float(g[2]), ki=float(g[3]), kd=float(g[4]),
                             field6=g[5], ppr=int(g[6]), period_ms=int(g[7]), n=int(g[8]),
                             data=np.array(rows)))
            i = k + 1
        else:
            i += 1
    return runs

def metrics(r, ref=None):
    d = r["data"]; t = d[:, 0] / 1000.0
    rl, rr = rpm(d[:, 1]), rpm(d[:, 2]); ra = (rl + rr) / 2
    pwm = (d[:, 3] + d[:, 4]) / 2
    w = (t >= WIN[0] - 1e-9) & (t <= WIN[1] + 1e-9)
    inb = (ra >= BAND[0]) & (ra <= BAND[1])
    first_in = t[np.argmax(inb)] if inb.any() else None
    # 기록 끝까지 밴드 안에 머무는 구간의 시작 (기록 길이 5 s로 한정된 참고값)
    hold = None
    if inb[-1]:
        idx = len(inb) - 1
        while idx > 0 and inb[idx - 1]: idx -= 1
        hold = t[idx]
    out = dict(trial=r["trial_no"], tag=r["tag"], load=r["load"], load_val=r["load_val"],
               kp=r["kp"], ki=r["ki"], kd=r["kd"], n_samples=len(t), t_end=t[-1],
               first_in_band_s=first_in, stays_in_band_from_s=hold,
               peak_rpm=ra.max(), peak_t=t[ra.argmax()],
               mean_rpm_win=ra[w].mean(), mean_mps_win=mps(ra[w].mean()),
               mae_target_win=np.abs(ra[w] - TARGET).mean(),
               std_rpm_win=ra[w].std(ddof=1),
               min_rpm_win=ra[w].min(), max_rpm_win=ra[w].max(),
               frac_in_band_win=inb[w].mean(),
               mean_pwm_win=pwm[w].mean(), mean_pwm_l=d[w, 3].mean(), mean_pwm_r=d[w, 4].mean(),
               mean_rpm_l=rl[w].mean(), mean_rpm_r=rr[w].mean())
    if ref is not None:
        rd = ref["data"]; rra = (rpm(rd[:, 1]) + rpm(rd[:, 2])) / 2
        out["mean_diff_vs_ref"] = out["mean_rpm_win"] - rra[w].mean()
        out["mean_abs_pointwise_vs_ref"] = np.abs(ra[w] - rra[w]).mean()
    return out, t, ra, pwm

if __name__ == "__main__":
    runs = parse(RAW)
    os.makedirs(os.path.join(BASE, "data", "trials"), exist_ok=True)
    ref = [r for r in runs if r["trial_no"] == "14"][0]
    res = []
    for r in runs:
        m, t, ra, pwm = metrics(r, ref)
        res.append(m)
        fn = os.path.join(BASE, "data", "trials", f"trial{r['trial_no']}_{r['tag']}_{r['load']}.csv")
        with open(fn, "w", newline="") as f:
            wr = csv.writer(f)
            wr.writerow(["time_s", "pulse_l", "pulse_r", "pwm_l", "pwm_r", "rpm_l", "rpm_r", "rpm_avg", "mps_avg_encoder", "target_rpm"])
            d = r["data"]
            for i in range(len(t)):
                wr.writerow([f"{t[i]:.1f}", *d[i, 1:], f"{rpm(d[i,1]):.3f}", f"{rpm(d[i,2]):.3f}",
                             f"{ra[i]:.3f}", f"{mps(ra[i]):.4f}", TARGET])
    keys = ["trial","tag","load","kp","ki","kd","n_samples","first_in_band_s","stays_in_band_from_s","peak_rpm","peak_t",
            "mean_rpm_win","mean_mps_win","mae_target_win","std_rpm_win","min_rpm_win","max_rpm_win","frac_in_band_win",
            "mean_pwm_win","mean_rpm_l","mean_rpm_r","mean_diff_vs_ref","mean_abs_pointwise_vs_ref"]
    with open(os.path.join(BASE, "data", "summary_metrics.csv"), "w", newline="") as f:
        wr = csv.writer(f); wr.writerow(keys)
        for m in res:
            wr.writerow([(f"{m[k]:.4f}" if isinstance(m[k], (float, np.floating)) else m[k]) for k in keys])
    for m in res:
        print(f"T{m['trial']} {m['tag']:8s} {m['load']:7s} Kp={m['kp']:.2f} Ki={m['ki']:.6f} Kd={m['kd']:.2f} n={m['n_samples']} "
              f"first={m['first_in_band_s']} hold={m['stays_in_band_from_s']} peak={m['peak_rpm']:.2f}@{m['peak_t']:.1f} "
              f"mean={m['mean_rpm_win']:.2f}({m['mean_mps_win']:.4f}) MAE={m['mae_target_win']:.2f} sd={m['std_rpm_win']:.2f} "
              f"min={m['min_rpm_win']:.2f} inband={m['frac_in_band_win']*100:.0f}% PWM={m['mean_pwm_win']:.1f} "
              f"L={m['mean_rpm_l']:.2f} R={m['mean_rpm_r']:.2f} dRef={m['mean_diff_vs_ref']:+.2f} ptw={m['mean_abs_pointwise_vs_ref']:.2f}")
