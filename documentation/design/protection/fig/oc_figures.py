#!/usr/bin/env python3
"""
Figures for design/protection/protection.tex (oc_*.pdf).

oc_fault_current.pdf : arm current of an MMC before and after a DC fault.
Before the fault the arm carries a DC component and an AC component; the
fault occurs at the peak of the arm current, and from then on the current
rises linearly with the system-dependent di/dt.  Two levels are drawn: the
protection setting I_prot, at which the overcurrent is detected, and the
turn-off capability I_off of the IGBT.  The detection delay t_d separates
the instant the current crosses I_prot from the instant the IGBTs block, and
the current rises by di/dt * t_d in between.  Panel (a), top, shows the whole
waveform, panel (b), below it, the first 0.35 ms after the fault.

All quantities are per unit of the pre-fault arm-current peak and are
illustrative values chosen for the figure (listed below as PARAMS), not
design values.  numpy + matplotlib only.  Run from this directory.
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.rcParams.update({
    "font.size": 11, "axes.titlesize": 11, "axes.labelsize": 11,
    "legend.fontsize": 9.5, "axes.grid": True, "grid.color": "#d9d9d9",
    "grid.linewidth": 0.8, "axes.edgecolor": "#8a8a8a", "axes.linewidth": 0.8,
    "legend.framealpha": 1.0, "legend.edgecolor": "#c9c7c2", "pdf.fonttype": 42,
})
BLUE, GREEN, GRAY, RED, ORANGE = "#1f77b4", "#2e8b57", "#5c5c5c", "#c0392b", "#d98c1f"

# ---- illustrative parameter set (per unit of the pre-fault arm peak) ----
PARAMS = dict(
    f=60.0,        # Hz, system frequency
    i_dc=1/3,      # pu, DC component of the arm current, I_d / 3
    i_ac=2/3,      # pu, amplitude of the AC component, i_ac_hat / 2
    didt=4.0,      # pu/ms, rate of rise after the fault
    i_prot=1.5,     # pu, protection setting (overcurrent threshold)
    i_off=2.0,     # pu, turn-off capability of the IGBT
    t_d=0.100,     # ms, delay between crossing I_prot and blocking
)
p = PARAMS
w = 2*np.pi*p["f"]/1000.0                       # rad/ms

# pre-fault arm current, fault at t = 0 at the peak of the waveform
t_pre = np.linspace(-1.5/p["f"]*1000, 0.0, 800)   # 1.5 periods before
i_pre = p["i_dc"] + p["i_ac"]*np.cos(w*t_pre)
i_peak = p["i_dc"] + p["i_ac"]                   # = 1.0 pu

t_prot = (p["i_prot"] - i_peak)/p["didt"]          # ms, current reaches I_prot
t_blk = t_prot + p["t_d"]                         # ms, IGBTs block
i_blk = i_peak + p["didt"]*t_blk                 # pu, current at blocking
t_off = (p["i_off"] - i_peak)/p["didt"]          # ms, current would reach I_off
t_end = t_off + 0.07

t_rise = np.linspace(0.0, t_blk, 50)
i_rise = i_peak + p["didt"]*t_rise
t_cont = np.linspace(t_blk, t_end, 50)           # without blocking
i_cont = i_peak + p["didt"]*t_cont

print(f"t_prot = {t_prot*1000:.0f} us, t_blk = {t_blk*1000:.0f} us, "
      f"i_blk = {i_blk:.2f} pu, t_off = {t_off*1000:.0f} us, "
      f"margin = {p['i_off']-i_blk:.2f} pu")

fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(6.0, 6.4))

def limits(ax):
    ax.axhline(p["i_off"], color=RED, lw=1.2)
    ax.axhline(p["i_prot"], color=ORANGE, lw=1.2, ls="--")

# ---- (a) whole waveform ------------------------------------------------
ax = ax1
limits(ax)
ax.plot(t_pre, i_pre, color=BLUE, lw=1.6)
ax.plot(t_rise, i_rise, color=BLUE, lw=1.6)
ax.plot(t_cont, i_cont, color=BLUE, lw=1.0, ls=":")
ax.axhline(p["i_dc"], color=GRAY, lw=0.8, ls="-.")
ax.axvline(0.0, color=GRAY, lw=0.8)
ax.text(-0.4, 2.35, "fault", color=GRAY, ha="right", va="top", fontsize=9.5)
ax.text(-24.5, p["i_dc"]+0.05, r"$I_d/3$", color=GRAY, fontsize=9.5)
ax.text(-24.5, p["i_off"]+0.05, r"$I_{off}$", color=RED, fontsize=9.5)
ax.text(-24.5, p["i_prot"]+0.05, r"$I_{prot}$", color=ORANGE, fontsize=9.5)
ax.set_xlim(t_pre[0], 1.2)
ax.set_ylim(-0.5, 2.4)
ax.set_xlabel("Time in ms")
ax.set_ylabel(r"Arm current $i_{arm}$ in pu")
ax.set_title("(a) arm current, fault at the peak", fontsize=10)

# ---- (b) zoom on the rise ----------------------------------------------
ax = ax2
limits(ax)
ax.plot(t_rise, i_rise, color=BLUE, lw=1.8)
ax.plot(t_cont, i_cont, color=BLUE, lw=1.0, ls=":")
ax.text(t_end-0.006, 2.17, "without blocking", color=BLUE, ha="right",
        va="top", fontsize=9)
ax.plot([t_prot], [p["i_prot"]], "o", color=ORANGE, ms=5, zorder=5)
ax.plot([t_blk], [i_blk], "s", color=GREEN, ms=5, zorder=5)
ax.axvline(t_prot, color=ORANGE, lw=0.8, ls=":")
ax.axvline(t_blk, color=GREEN, lw=0.8, ls=":")
# delay t_d
y_td = 1.12
ax.annotate("", xy=(t_blk, y_td), xytext=(t_prot, y_td),
            arrowprops=dict(arrowstyle="<->", color=GREEN, lw=1.0))
ax.text((t_prot+t_blk)/2, y_td-0.04, r"$t_d$", color=GREEN, ha="center",
        va="top", fontsize=10)
# current rise during t_d
x_di = t_blk + 0.025
ax.annotate("", xy=(x_di, i_blk), xytext=(x_di, p["i_prot"]),
            arrowprops=dict(arrowstyle="<->", color=GREEN, lw=1.0))
ax.text(x_di+0.008, (i_blk+p["i_prot"])/2,
        r"$\dfrac{di}{dt}\cdot t_d$", color=GREEN, va="center", fontsize=10)
# margin to I_off
x_m = t_blk + 0.025
ax.annotate("", xy=(x_m, p["i_off"]), xytext=(x_m, i_blk),
            arrowprops=dict(arrowstyle="<->", color=RED, lw=1.0))
ax.text(x_m+0.008, (p["i_off"]+i_blk)/2, "margin", color=RED, va="center",
        fontsize=9.5)
ax.text(0.005, p["i_off"]+0.03, r"$I_{off}$ turn-off capability", color=RED,
        fontsize=9.5, va="bottom")
ax.text(0.005, p["i_prot"]+0.03, r"$I_{prot}$ protection setting", color=ORANGE,
        fontsize=9.5, va="bottom")
ax.text(t_prot, 0.97, "detection", color=ORANGE, ha="center", va="top",
        fontsize=9.5)
ax.text(t_blk, 0.97, "blocking", color=GREEN, ha="center", va="top",
        fontsize=9.5)
ax.set_xlim(0.0, t_end)
ax.set_ylim(0.9, 2.2)
ax.set_xlabel("Time after the fault in ms")
ax.set_ylabel(r"Arm current $i_{arm}$ in pu")
ax.set_title("(b) rise to the blocking instant", fontsize=10)

fig.tight_layout(h_pad=1.5)
# slope label parallel to the line, offset below it (angle taken from the
# display transform, so it follows the axes aspect)
x0, x1 = 0.04, 0.10
p0 = ax2.transData.transform((x0, i_peak + p["didt"]*x0))
p1 = ax2.transData.transform((x1, i_peak + p["didt"]*x1))
ang = np.degrees(np.arctan2(p1[1]-p0[1], p1[0]-p0[0]))
ax2.text(0.062, i_peak + p["didt"]*0.062 - 0.11, r"slope $di/dt$", color=BLUE,
         fontsize=10, rotation=ang, rotation_mode="anchor", ha="center",
         va="center")
fig.savefig("oc_fault_current.pdf")
