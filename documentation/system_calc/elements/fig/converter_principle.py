"""Figures of the converter section (arm voltages and currents, third harmonic injection).

arm_currents.pdf   arm currents of phase a, rectifier and inverter, example converter (offset I_d / 3)
arm_voltages.pdf   DC, converter and reactor voltages of the arms of phase a, rectifier, example converter
third_harmonic.pdf arm voltages in per unit of U_dpp / 2 at m = 1.1, without and with third harmonic injection

The example converter is that of the worked example (tools/example_data.py, station at -1000 MW and at +1000 MW at
the PCC). Currents and voltages in the directions of Figure converter-setup (IEC 62747): I_valve from the positive
towards the negative DC terminal, i.e. the negative of the arm currents of the hvdc_lf code. Run from the document
folder:
    python elements/fig/converter_principle.py
"""

import math
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "tools"))
from example_data import STATION_POINT, arm_reactor, converter, cs, st, station  # noqa: E402

BLUE, RED, GREY, GREEN = "#1f5fbf", "#c81e1e", "#808080", "#2e7d32"


def point(p_mw: float):
    """Converter result and one period of waveforms at the station point with P at the PCC."""
    cv = st.calculate(station, **(STATION_POINT | {"p_mw": p_mw})).result.station.converter
    inp = cs.input(u_valve_kv=cv.u_valve_kv, delta_valve_deg=cv.delta_valve_deg, i_valve_ka=cv.i_ac_ka,
                   delta_i_valve_deg=cv.delta_i_valve_deg, u_dc_kv=cv.u_dc_kv)
    return cv, cs.waveforms(converter, arm_reactor, inp, samples=360)


def style(ax, ylabel):
    ax.set_xlabel("ωt [°]")
    ax.set_ylabel(ylabel)
    ax.set_xticks(range(0, 361, 90))
    ax.set_xlim(0, 360)
    ax.grid(alpha=0.3)
    ax.legend(fontsize=7, loc="best")


# --- arm currents: rectifier and inverter ------------------------------------------------------------------------
fig, axes = plt.subplots(1, 2, figsize=(11, 3.4), sharey=True)
for ax, p, title in zip(axes, (-1000.0, 1000.0), ("rectifier", "inverter")):
    cv, w = point(p)
    ang = [r["angle_deg"] for r in w]
    ax.plot(ang, [-r["i_upper_ka"] for r in w], color=RED, label="$i_{valve\\_u}$")
    ax.plot(ang, [-r["i_lower_ka"] for r in w], color=RED, ls="--", label="$i_{valve\\_l}$")
    ax.plot(ang, [r["i_ac_ka"] for r in w], color=GREY, lw=1, label="$i_{v}$")
    ax.axhline(cv.i_dc_ka / 3, color="black", lw=1, ls=":", label=f"$I_d / 3$ = {cv.i_dc_ka / 3:.3f} kA")
    ax.axhline(0, color="black", lw=0.5)
    ax.set_title(f"{title}, $P_{{ac}}$ = {cv.p_ac_mw:.0f} MW", fontsize=9)
    style(ax, "current [kA]")
fig.tight_layout()
fig.savefig(HERE / "arm_currents.pdf")

# --- arm voltages: DC, converter, reactor, rectifier -------------------------------------------------------------
cv, w = point(-1000.0)
ang = [r["angle_deg"] for r in w]
u_half = cv.u_dc_kv / 2
uv_pk = math.sqrt(2) * cv.u_valve_kv / math.sqrt(3)
u_v = [uv_pk * math.cos(math.radians(a - cv.delta_deg)) for a in ang]          # valve-side phase voltage
fig, axes = plt.subplots(1, 2, figsize=(11, 3.4), gridspec_kw={"width_ratios": [3, 2]})
ax = axes[0]
ax.axhline(u_half, color="black", lw=1, ls=":", label="$U_{dpp} / 2$")
ax.plot(ang, [r["e_kv"] for r in w], color=GREEN, label="$e$, converter voltage")
ax.plot(ang, [r["u_upper_kv"] for r in w], color=BLUE, label="$u_{valve\\_u}$")
ax.plot(ang, [r["u_lower_kv"] for r in w], color=BLUE, ls="--", label="$u_{valve\\_l}$")
ax.axhline(0, color="black", lw=0.5)
ax.set_title("arm voltages, rectifier: $u_{valve\\_u}, u_{valve\\_l} \\geq 0$", fontsize=9)
style(ax, "voltage [kV]")
ax = axes[1]
ax.plot(ang, [r["e_kv"] - v for r, v in zip(w, u_v)], color=BLUE, label="$u_{L\\_u}$")
ax.plot(ang, [v - r["e_kv"] for r, v in zip(w, u_v)], color=BLUE, ls="--", label="$u_{L\\_l}$")
ax.axhline(0, color="black", lw=0.5)
ax.set_title("arm reactor voltages", fontsize=9)
style(ax, "voltage [kV]")
fig.tight_layout()
fig.savefig(HERE / "arm_voltages.pdf")

# --- third harmonic injection: per unit of U_dpp / 2 -------------------------------------------------------------
m = 1.1
ang = [k for k in range(361)]
e = [m * math.cos(math.radians(a)) for a in ang]
e3 = [-m / 6 * math.cos(math.radians(3 * a)) for a in ang]
fig, axes = plt.subplots(1, 2, figsize=(11, 3.4), sharey=True)
for ax, third in zip(axes, (False, True)):
    tot = [x + (y if third else 0.0) for x, y in zip(e, e3)]
    ax.axhline(1, color="black", lw=1, ls=":")
    ax.axhline(-1, color="black", lw=1, ls=":")
    ax.plot(ang, e, color=GREEN, lw=1, label="$e / (U_{dpp} / 2)$, fundamental")
    if third:
        ax.plot(ang, e3, color=GREY, lw=1, label="$e_3 / (U_{dpp} / 2)$")
        ax.plot(ang, tot, color=GREEN, lw=2, label="$(e + e_3) / (U_{dpp} / 2)$")
    ax.plot(ang, [1 - x for x in tot], color=BLUE, label="$u_{valve\\_u} / (U_{dpp} / 2)$")
    ax.axhline(0, color="black", lw=0.5)
    lo = min(1 - x for x in tot)
    ax.set_title(("with" if third else "without") + f" third harmonic, m = {m:g}: lowest arm voltage {lo:+.3f} pu",
                 fontsize=9)
    style(ax, "per unit of $U_{dpp} / 2$")
fig.tight_layout()
fig.savefig(HERE / "third_harmonic.pdf")
print("wrote arm_currents.pdf, arm_voltages.pdf, third_harmonic.pdf in", HERE)
