#!/usr/bin/env python3
"""
Date: 9 March 2026 17:56 GMT; updated 10th March 2026 23:39 GMT

Model G 1D proton-like batch search (non-GUI) + plug-in scoring module for that workflow

............
- Written by Brendan Darrer aided by ChatGPT 5.4 (extensive thinking)
- adapted from: @ https://github.com/blue-science/subquantum_kinetics/blob/master/particle.nb and
https://github.com/frostburn/tf2-model-g with https://github.com/frostburn/tf2-model-g/blob/master/docs/overview.pdf
- with ChatGPT 5.4 writing it and Brendan guiding it to produce a clean code.

Install:
    pip3 install numpy scipy matplotlib imageio imageio[ffmpeg]

Tested for: Ubuntu 24.04.3 LTS on i7-4790 (Optiplex 7020/9020), Python 3.10+
............

Built from the same 1D Model G equations used in Brendan's GUI explorer,
but refactored into a command-line batch search that scores each trial
against a Kelly-style proton target profile.

What it does
------------
1) Builds a Kelly-style proton target from the electric Sachs form factor G_E^p(Q^2)
   using a Kelly-style relativistic inversion to rho(r).
2) Runs many 1D Model G simulations over a user-defined parameter grid.
3) Compares the final pY(x) profile against the Kelly target by shape only
   (normalized profile + mirrored surface profile x^2 rho), because in SQK the
   substrate-potential units are being used as a proxy rather than literal
   charge-density units.
4) Writes CSV rankings and a PNG comparing the best SQK candidate with the target.

Typical use
-----------
python3 model_g_particle_1d_proton_batch_search_1b.py

Faster smoke test
-----------------
python3 model_g_particle_1d_proton_batch_search_1b.py --nx 41 --tfinal 6 --dy 9.5,10.5,12 --b 27,28,29

Note to Brendan (not necessarily others):
python3 -m venv tf-env
source tf-env/bin/activate
==================
"The best next step is for me to turn your GUI code into a non-GUI batch search script that automatically scores 
each run against a Kelly-style proton target profile and writes out the top candidate parameter sets." 
Yes, thanks. Can you do this?

ChatGPT 5.4:

Thought for 26m 49s

Yes — I made the non-GUI batch search script and also ran a quick coarse search.

Files:
Batch search script
Quick-search summary
Quick-search top candidates CSV
Best candidate vs Kelly proton PNG
Best candidate profiles NPZ

What the script does:

uses the same 1D Model G equations as your GUI

builds a Kelly-style proton target profile

compares the final SQK pY(x) shape against that target after normalization

also compares the mirrored surface profile 

x^2 pY(x)

writes ranked candidate parameter sets to CSV

From the quick coarse run I did, the current best provisional proton-like candidate was:

dy = 12.0
b = 29.0
g = 0.09
amp = 1.0
sx = 1.0
st = 1.5
Tseed = 3.0
sign = -1

with:

pY_core = 0.288756...
Qproxy_int_pYdx = 0.164173...
polarity = positive-polarity (proton-like)

One caveat: that run was intentionally coarse (nx=41, Tfinal=6) just to get a fast first pass, so this is 
a provisional best candidate, not yet a high-resolution final fit.

You can run the script like this:

python3 /mnt/data/model_g_particle_1d_proton_batch_search_1b.py

or for the same quick sweep I used:

python3 /mnt/data/model_g_particle_1d_proton_batch_search_1b.py \
  --outdir /mnt/data/model_g_proton_batch_search_quick_1b \
  --nx 41 --tfinal 6 \
  --dy 9.5,10.5,12.0 \
  --b 27,28,29 \
  --g 0.09,0.10,0.11 \
  --amp 1.0 \
  --sx 0.9,1.0,1.1 \
  --st 1.5 \
  --Tseed 3.0

The natural next step is a second-stage refinement around that neighbourhood with a finer grid and longer runtime.

Brendan: Thank you ChatGPT! I'll be very interested to review work you've just done!!

ChatGPT 5.4:

Thought for 5s

You’re very welcome, Brendan.

A good way to review it is to start with the plot and summary first:

Best candidate vs Kelly proton PNG

Quick-search summary

Top candidates CSV

Then, when you want the mechanics, look at:

Batch search script

Best candidate profiles NPZ

The main thing to check is whether the best candidate really gives you the kind of single broad positive proton-like 
core you want, rather than a more neutron-like or overly oscillatory profile in the SQK substrate language.

Once you’ve had a look, send me your impressions and I’ll help you do the next refinement pass.

......UPDATED PART 10th March 2026 23:59-----------

---------
Brendan: Yes, thank you, do this: "I can now turn this into a concrete Python scoring module that plugs into 
your model_g_particle_1d_proton_batch_search_1b.py workflow."

Thought for 10m 3s

ChatGPT 5.4:

Done — I made a plug-in scoring module for that workflow:

model_g_sqk_scoring_module_1a.py

It is built around the logic we discussed: use the neutral/neutron-like branch to anchor the length scale via the 
Compton wavelength, use the proton-like branch to calibrate charge, and only then apply the Brown/LaViolette 
M/Q ratio to get an active-mass scale. That matches the book’s use of the Turing wavelength as the particle Compton 
wavelength, its treatment of Qy/ρy as the active-charge side, Sg as active gravitational mass, and the proton-like 
state as a secondary bifurcation off a neutral branch.

The module gives you three main entry points:

- score_neutron_branch(...)
- score_proton_branch(...)
- combine_neutron_proton_scores(...)

It expects your solver output in a simple dict like:

sim = {
    "r": r,
    "G": G,
    "X": X,
    "Y": Y,
    "G0": G0,
    "X0": X0,
    "Y0": Y0,
}

and your parameter set as:

params = ModelGParams(
    A=A, B=B, Dg=Dg, Dx=Dx, Dy=Dy,
    k1=k1, k2=k2, km2=km2, k3=k3, k4=k4, k5=k5,
)

Minimal hook inside your batch-search script:

from model_g_sqk_scoring_module_1a import (
    ModelGParams,
    score_neutron_branch,
    score_proton_branch,
    combine_neutron_proton_scores,
)

params = ModelGParams(
    A=A, B=B, Dg=Dg, Dx=Dx, Dy=Dy,
    k1=k1, k2=k2, km2=km2, k3=k3, k4=k4, k5=k5,
)

neutron_sim = {"r": r, "G": G_neu, "X": X_neu, "Y": Y_neu, "G0": G0, "X0": X0, "Y0": Y0}
proton_sim  = {"r": r, "G": G_pro, "X": X_pro, "Y": Y_pro, "G0": G0, "X0": X0, "Y0": Y0}

score_n = score_neutron_branch(neutron_sim, params)
score_p = score_proton_branch(
    proton_sim,
    params,
    neutron_length_scale_m_per_unit=score_n.length_scale_m_per_unit,
)

calib = combine_neutron_proton_scores(score_n, score_p)
trial_score = calib.combined_score
print(calib.length_scale_m_per_unit, calib.charge_scale_c_per_sim, calib.active_mass_scale_kg_per_sim)

A few useful things it measures automatically:

- λ0 from zero crossings
- core radius and RMS radius
- neutron neutrality error
- proton Y-up / X-down core bias
- core source charge vs far-field 1/r charge consistency
- near-threshold penalty
- SI calibration scales for length, charge, and active mass

I kept it generic because I do not have your exact model_g_particle_1d_proton_batch_search_1b.py source file 
in this thread, so this is a drop-in module rather than an exact in-place patch. Upload that file and I’ll 
wire the calls into the exact spots for you.
---------

Brendan: Okay, I will upload "model_g_particle_1d_proton_batch_search_1b.py" . "Upload that file and I’ll 
wire the calls into the exact spots for you." Yes, please do that. Thanks!

ChatGPT 5.4:

I’ve got your batch-search script open now. I’m checking the scoring module against its existing data structures so 
I can splice it in without breaking the current proton-target workflow.

I’ve patched a new 1d version and I’m lint-checking it now. The main change is that it keeps your original Kelly 
proton scoring, but adds a compatible SQK proxy-calibration layer for this specific shifted-equation solver rather 
than forcing the older module’s chapter-12 parameter assumptions onto it.

Thought for 6m 24s

I’ve wired it into your uploaded batch-search script and saved a patched version here:

model_g_particle_1d_proton_batch_search_1d.py

Your original 1b script stays intact in spirit: it still does the Kelly-style proton target scoring and ranking workflow 
from the uploaded file, but now it also computes an SQK proxy-calibration block alongside it. 

model_g_particle_1d_proton_batc…

What changed in 1d:

- keeps the original Kelly proton shape score
- adds SQK proxy metrics compatible with this shifted GUI-equation solver
- writes:
    - score_sqk_proxy
    - score_total_combined
    - rank_score
    - SQK proxy calibration columns into the CSVs
    - best_candidate_sqk_proxy.json
- adds CLI options:
    --rank-by kelly|sqk|combined
    --sqk-weight 0.35
    --neutron-length-scale-m-per-unit ...

The important adjustment is this: your earlier scoring module assumed a more chapter-12-style reaction-rate 
parameterization, while your uploaded 1b script uses the shifted perturbation form pG, pX, pY. So in 1d I 
adapted the charge-like and G-like source estimates to this exact solver rather than forcing a mismatched 
parameter map onto it. 

model_g_particle_1d_proton_batc…

Use it like this:

python3 model_g_particle_1d_proton_batch_search_1d.py

Pure old-style Kelly ranking:

python3 model_g_particle_1d_proton_batch_search_1d.py --rank-by kelly --sqk-weight 0

Hybrid ranking:

python3 model_g_particle_1d_proton_batch_search_1d.py --rank-by combined --sqk-weight 0.35

With a neutron anchor later:

python3 model_g_particle_1d_proton_batch_search_1d.py \
  --neutron-length-scale-m-per-unit 1.23e-15

I also smoke-tested the patched script with a tiny one-run scan and it completed successfully. One useful early finding: 
the current sqk_q_core_proxy sign came out opposite to the positive pY_core sign in that quick test. That does not break 
the script, but it does suggest we may want to flip the proxy charge-sign convention after you inspect a few real runs.

The next best step is to upload your neutron-like batch script too, so I can make the proton script read the neutron 
anchor automatically instead of using the proton fallback.

Brendan: What do you mean by "neutron-like batch script"?
Thought for 9s

ChatGPT 5.4:

I meant a separate batch-search script for the neutral / neutron-like branch of Model G.

So, analogous to your proton script:

- model_g_particle_1d_proton_batch_search_1b.py → searches for proton-like charged solutions

- a “neutron-like batch script” would search for neutral particle solutions

In practice, that neutron-like script would do the same sort of things:

- scan parameters
- run the 1D particle solver
- measure profile features
- rank candidates

But its scoring would be different. Instead of rewarding positive charge bias, it would reward things like:

- near-zero net electric bias
- balanced pX and pY
- stable neutral core-shell structure
- clean shell spacing / Turing wavelength
- good outer decay back to the steady state

The reason I mentioned it is that we said the best calibration route is:

1. find a neutron-like stable solution first
to set the length scale from the Compton wavelength

2. then find a proton-like nearby charged solution
to set the charge scale

So by “upload your neutron-like batch script,” I meant:

- if you already have a separate code for searching the neutral branch, upload that
- if you do not already have one, then I meant we should make one next, probably by adapting your proton batch 
script into something like:

model_g_particle_1d_neutron_batch_search_1a.py

So I was not referring to some official existing LaViolette file — just a neutral-branch version of your proton 
search code.

The cleanest next step would be for me to build that neutron-search script from your current proton-search one.
-----------------------------
==================
"""

from __future__ import annotations

import argparse
import csv
import itertools
import json
import math
import os
import sys
import time
from dataclasses import dataclass, asdict
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.integrate import solve_ivp


# -----------------------------------------------------------------------------
# Optional SQK scoring-module bridge (used if available, with local fallbacks)
# -----------------------------------------------------------------------------

_THIS_DIR = Path(__file__).resolve().parent
if str(_THIS_DIR) not in sys.path:
    sys.path.insert(0, str(_THIS_DIR))

try:
    from model_g_sqk_scoring_module_1a import (  # type: ignore
        E_CHARGE,
        M_ACTIVE_PER_Q_BROWN_SI,
        FM_TO_M,
        estimate_lambda0 as sqk_estimate_lambda0,
        first_core_boundary as sqk_first_core_boundary,
        moving_average_by_units as sqk_moving_average_by_units,
        fit_a_over_r_plus_b as sqk_fit_a_over_r_plus_b,
    )
    HAVE_SQK_MODULE = True
except Exception:
    HAVE_SQK_MODULE = False
    E_CHARGE = 1.602176634e-19
    M_ACTIVE_PER_Q_BROWN_SI = 3.9e13
    FM_TO_M = 1.0e-15

    def sqk_estimate_lambda0(r: np.ndarray, phi: np.ndarray) -> float:
        zc = []
        for i in range(len(phi) - 1):
            y1 = phi[i]
            y2 = phi[i + 1]
            if y1 == 0.0:
                zc.append(float(r[i]))
            elif y1 * y2 < 0.0:
                frac = abs(y1) / (abs(y1) + abs(y2))
                zc.append(float(r[i] + frac * (r[i + 1] - r[i])))
        if len(zc) >= 4:
            return float(zc[3] - zc[1])
        if len(zc) >= 3:
            return float(2.0 * (zc[2] - zc[1]))
        if len(zc) >= 2:
            return float(2.0 * (zc[1] - zc[0]))
        return float("nan")

    def sqk_first_core_boundary(r: np.ndarray, phi: np.ndarray) -> float:
        zc = []
        for i in range(len(phi) - 1):
            y1 = phi[i]
            y2 = phi[i + 1]
            if y1 == 0.0:
                zc.append(float(r[i]))
            elif y1 * y2 < 0.0:
                frac = abs(y1) / (abs(y1) + abs(y2))
                zc.append(float(r[i] + frac * (r[i + 1] - r[i])))
        if not zc:
            return float(r[min(len(r) - 1, max(2, len(r) // 20))])
        return float(max(zc[0], r[2]))

    def sqk_moving_average_by_units(r: np.ndarray, y: np.ndarray, window_units: float) -> np.ndarray:
        dr = float(r[1] - r[0])
        nwin = max(3, int(round(window_units / max(dr, 1.0e-30))))
        if nwin % 2 == 0:
            nwin += 1
        ker = np.ones(nwin, dtype=float) / nwin
        return np.convolve(y, ker, mode="same")

    def sqk_fit_a_over_r_plus_b(r: np.ndarray, y: np.ndarray, r_min: float) -> tuple[float, float, float]:
        mask = r >= r_min
        if np.count_nonzero(mask) < 8:
            return float("nan"), float("nan"), 1.0
        rr = r[mask]
        yy = y[mask]
        A = np.column_stack([1.0 / np.maximum(rr, 1.0e-30), np.ones_like(rr)])
        coeff, *_ = np.linalg.lstsq(A, yy, rcond=None)
        a = float(coeff[0])
        b = float(coeff[1])
        fit = a / rr + b
        rel = float(np.sqrt(np.mean((yy - fit) ** 2)) / (np.sqrt(np.mean(yy ** 2)) + 1.0e-30))
        return a, b, rel


# -----------------------------------------------------------------------------
# Model G core (same equations / conventions as GUI code)
# -----------------------------------------------------------------------------

@dataclass
class ModelParams:
    a: float = 14.0
    b: float = 29.0
    dx: float = 1.0
    dy: float = 12.0
    p: float = 1.0
    q: float = 1.0
    g: float = 0.1
    s: float = 0.0
    u: float = 0.0
    v: float = 0.0
    w: float = 0.0


@dataclass
class SeedParams:
    sign: int = -1
    amp: float = 1.0
    sx: float = 1.0
    st: float = 1.5
    Tseed: float = 3.0
    nseeds: int = 1
    sep: float = 3.303 / 2.0


@dataclass
class GridParams:
    L: float = 20.0
    nx: int = 51
    Tfinal: float = 8.0
    max_step: float = 0.1
    rtol: float = 1e-4
    atol: float = 1e-6
    dense: bool = False


def _bell(s: float, x: np.ndarray | float) -> np.ndarray | float:
    s = float(s)
    if s <= 0:
        if np.isscalar(x):
            return 0.0
        return np.zeros_like(x)
    return np.exp(- (x / s) ** 2 / 2.0)


def make_chi(xgrid: np.ndarray, t: float, sp: SeedParams) -> np.ndarray:
    env_t = _bell(sp.st, t - sp.Tseed)
    if sp.nseeds == 1:
        env_x = _bell(sp.sx, xgrid)
    elif sp.nseeds == 2:
        env_x = _bell(sp.sx, xgrid + sp.sep) + _bell(sp.sx, xgrid - sp.sep)
    else:
        env_x = _bell(sp.sx, xgrid + 3.314) + _bell(sp.sx, xgrid) + _bell(sp.sx, xgrid - 3.314)
    return float(sp.sign) * float(sp.amp) * env_x * env_t


class ModelG1D:
    def __init__(self, mp: ModelParams, gp: GridParams, sp: SeedParams):
        self.mp = mp
        self.gp = gp
        self.sp = sp

        self.x = np.linspace(-gp.L / 2.0, gp.L / 2.0, int(gp.nx))
        if len(self.x) < 5:
            raise ValueError("nx too small; use >= 21")
        self.dx_space = self.x[1] - self.x[0]

        denom = (mp.q - mp.g * mp.p)
        if abs(denom) < 1e-12:
            raise ValueError("Invalid params: q - g*p too close to 0")
        self.G0 = (mp.a + mp.g * mp.w) / denom
        self.X0 = (mp.p * mp.a + mp.q * mp.w) / denom
        self.Y0 = ((mp.s * self.X0 ** 2 + mp.b) * self.X0 / (self.X0 ** 2 + mp.u)) if abs(self.X0 ** 2 + mp.u) > 1e-12 else 0.0

    def laplacian(self, u: np.ndarray) -> np.ndarray:
        dudxx = np.zeros_like(u)
        dx2 = self.dx_space ** 2
        dudxx[1:-1] = (u[2:] - 2.0 * u[1:-1] + u[:-2]) / dx2
        return dudxx

    def grad(self, u: np.ndarray) -> np.ndarray:
        dudx = np.zeros_like(u)
        dudx[1:-1] = (u[2:] - u[:-2]) / (2.0 * self.dx_space)
        return dudx

    def pack(self, pG: np.ndarray, pX: np.ndarray, pY: np.ndarray) -> np.ndarray:
        return np.concatenate([pG, pX, pY])

    def unpack(self, y_flat: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        nx = len(self.x)
        return y_flat[:nx], y_flat[nx:2 * nx], y_flat[2 * nx:3 * nx]

    def rhs(self, t: float, y_flat: np.ndarray) -> np.ndarray:
        mp = self.mp
        pG, pX, pY = self.unpack(y_flat)

        lapG = self.laplacian(pG)
        lapX = self.laplacian(pX)
        lapY = self.laplacian(pY)

        dGdx = self.grad(pG)
        dXdx = self.grad(pX)
        dYdx = self.grad(pY)

        chi_vec = make_chi(self.x, t, self.sp)

        Xtot = pX + self.X0
        Ytot = pY + self.Y0

        nonlinear_s = mp.s * (Xtot ** 3 - self.X0 ** 3)
        nonlinear_xy = (Xtot ** 2 * Ytot - self.X0 ** 2 * self.Y0)

        dpGdt = lapG - mp.q * pG + mp.g * pX - mp.v * dGdx
        dpXdt = mp.dx * lapX - mp.v * dXdx + mp.p * pG - (1.0 + mp.b) * pX + mp.u * pY - nonlinear_s + nonlinear_xy + chi_vec
        dpYdt = mp.dy * lapY - mp.v * dYdx + mp.b * pX - mp.u * pY + (-nonlinear_xy + nonlinear_s)

        dpGdt[0] = dpGdt[-1] = 0.0
        dpXdt[0] = dpXdt[-1] = 0.0
        dpYdt[0] = dpYdt[-1] = 0.0

        return self.pack(dpGdt, dpXdt, dpYdt)

    def run(self, y0: np.ndarray | None = None, nframes: int = 30):
        nx = len(self.x)
        if y0 is None:
            y0 = np.zeros(3 * nx, dtype=float)

        t_eval = np.linspace(0.0, float(self.gp.Tfinal), int(nframes))
        sol = solve_ivp(
            fun=self.rhs,
            t_span=(0.0, float(self.gp.Tfinal)),
            y0=y0,
            method="BDF",
            t_eval=t_eval,
            max_step=float(self.gp.max_step),
            rtol=float(self.gp.rtol),
            atol=float(self.gp.atol),
            dense_output=bool(self.gp.dense),
        )
        return sol

    def diagnostics(self, y_flat: np.ndarray) -> dict:
        pG, pX, pY = self.unpack(y_flat)
        i0 = int(np.argmin(np.abs(self.x)))
        core = {
            "pY_core": float(pY[i0]),
            "pX_core": float(pX[i0]),
            "pG_core": float(pG[i0]),
        }

        Qproxy = float(np.trapezoid(pY, self.x))
        absY = np.abs(pY)
        peak = float(absY.max())
        if peak > 1e-12:
            half = 0.5 * peak
            idx = np.where(absY >= half)[0]
            fwhm = float(self.x[idx[-1]] - self.x[idx[0]]) if len(idx) >= 2 else 0.0
        else:
            fwhm = 0.0

        if core["pY_core"] > 0:
            pol = "positive-polarity (proton-like)"
        elif core["pY_core"] < 0:
            pol = "negative-polarity (electron-like)"
        else:
            pol = "neutral/zero"

        return {
            **core,
            "Qproxy_int_pYdx": Qproxy,
            "pY_peak_abs": peak,
            "pY_fwhm_abs": fwhm,
            "polarity_label": pol,
        }


# -----------------------------------------------------------------------------
# Kelly-style proton target profile
# -----------------------------------------------------------------------------

HBARC = 0.1973269804  # GeV*fm
MASS_P = 0.9382720813 # GeV


def G_Ep_kelly(Q2: np.ndarray) -> np.ndarray:
    tau = Q2 / (4.0 * MASS_P ** 2)
    return (1.0 - 0.24 * tau) / (1.0 + 10.98 * tau + 12.82 * tau ** 2 + 21.97 * tau ** 3)


def rho_from_GE_kelly(r_values: np.ndarray, G_of_Q2, m_geV: float, lambda_E: int = 0, nk: int = 1800) -> np.ndarray:
    kmax = 0.999 * (2.0 * m_geV / HBARC)
    k = np.linspace(1e-6, kmax, nk)
    k_geV = HBARC * k
    denom = 1.0 - (k_geV ** 2) / (4.0 * m_geV ** 2)
    Q2 = k_geV ** 2 / denom
    tau = Q2 / (4.0 * m_geV ** 2)
    rho_tilde = G_of_Q2(Q2) * (1.0 + tau) ** lambda_E
    rho = np.empty_like(r_values, dtype=float)
    for i, r in enumerate(r_values):
        if r == 0:
            j0 = np.ones_like(k)
        else:
            kr = k * r
            j0 = np.sin(kr) / kr
        rho[i] = (2.0 / np.pi) * np.trapezoid(k ** 2 * j0 * rho_tilde, k)
    # tiny far-tail numerical noise is not physically meaningful here
    tiny = 1e-5 * np.max(np.abs(rho))
    rho[np.abs(rho) < tiny] = 0.0
    return rho


# -----------------------------------------------------------------------------
# Search / scoring helpers
# -----------------------------------------------------------------------------


def parse_float_list(text: str) -> list[float]:
    return [float(part.strip()) for part in text.split(",") if part.strip()]


def normalized(y: np.ndarray) -> np.ndarray:
    peak = float(np.max(np.abs(y)))
    return y / peak if peak > 0 else y.copy()


def fwhm_abs(x: np.ndarray, y: np.ndarray) -> float:
    a = np.abs(y)
    peak = float(np.max(a))
    if peak <= 1e-12:
        return 0.0
    idx = np.where(a >= 0.5 * peak)[0]
    return float(x[idx[-1]] - x[idx[0]]) if len(idx) >= 2 else 0.0


def score_against_proton_target(x: np.ndarray, pY: np.ndarray, target_rho: np.ndarray) -> dict:
    i0 = int(np.argmin(np.abs(x)))
    core = float(pY[i0])
    Q = float(np.trapezoid(pY, x))
    peak = float(np.max(np.abs(pY)))
    if (not np.isfinite(peak)) or peak < 1e-12:
        return {
            "score_total": 1e9,
            "score_rho_rmse": 1e9,
            "score_surface_rmse": 1e9,
            "penalty_negative_lobes": 1e9,
            "penalty_core_sign": 1e9,
            "penalty_charge_sign": 1e9,
            "penalty_fwhm_rel": 1e9,
            "pY_core": core,
            "Qproxy_int_pYdx": Q,
            "pY_peak_abs": peak,
            "pY_fwhm_abs": 0.0,
        }

    pred_rho_n = normalized(pY)
    targ_rho_n = normalized(target_rho)

    pred_surface_n = normalized((x ** 2) * pY)
    targ_surface_n = normalized((x ** 2) * target_rho)

    rho_rmse = float(np.sqrt(np.mean((pred_rho_n - targ_rho_n) ** 2)))
    surface_rmse = float(np.sqrt(np.mean((pred_surface_n - targ_surface_n) ** 2)))

    negative_lobes = float(np.trapezoid(np.clip(-pred_rho_n, 0.0, None), x) / (x[-1] - x[0]))
    fwhm_pred = fwhm_abs(x, pY)
    fwhm_targ = fwhm_abs(x, target_rho)
    fwhm_rel = abs(fwhm_pred - fwhm_targ) / (fwhm_targ if fwhm_targ > 1e-12 else 1.0)

    penalty_core_sign = 0.0 if core > 0 else (2.0 + abs(core))
    penalty_charge_sign = 0.0 if Q > 0 else (1.0 + abs(Q))

    # Weighted shape score. Main target is the Kelly rho(r) shape;
    # surface term adds the mirrored x^2*rho presentation; penalties enforce proton-like polarity.
    score_total = (
        0.60 * rho_rmse
        + 0.20 * surface_rmse
        + 0.10 * negative_lobes
        + 0.10 * fwhm_rel
        + 0.50 * penalty_charge_sign
        + 1.00 * penalty_core_sign
    )

    return {
        "score_total": float(score_total),
        "score_rho_rmse": rho_rmse,
        "score_surface_rmse": surface_rmse,
        "penalty_negative_lobes": negative_lobes,
        "penalty_core_sign": penalty_core_sign,
        "penalty_charge_sign": penalty_charge_sign,
        "penalty_fwhm_rel": fwhm_rel,
        "pY_core": core,
        "Qproxy_int_pYdx": Q,
        "pY_peak_abs": peak,
        "pY_fwhm_abs": fwhm_pred,
    }



# -----------------------------------------------------------------------------
# SQK proxy-calibration helpers for this shifted-equation solver
# -----------------------------------------------------------------------------

PROTON_COMPTON_WAVELENGTH_M = 1.3214098553893346e-15


def shell_spacing_error_radial(r: np.ndarray, phi: np.ndarray) -> float:
    zc: list[float] = []
    for i in range(len(phi) - 1):
        y1 = phi[i]
        y2 = phi[i + 1]
        if y1 == 0.0:
            zc.append(float(r[i]))
        elif y1 * y2 < 0.0:
            frac = abs(y1) / (abs(y1) + abs(y2))
            zc.append(float(r[i] + frac * (r[i + 1] - r[i])))
    if len(zc) < 5:
        return 1.0
    half = np.diff(np.asarray(zc, dtype=float))
    mean_half = float(np.mean(half))
    if mean_half <= 0.0:
        return 1.0
    return float(np.std(half) / mean_half)


def integrate_spherical_proxy(r: np.ndarray, rho: np.ndarray, r_max: float, *, absolute: bool = False) -> float:
    mask = r <= r_max
    if np.count_nonzero(mask) < 2:
        return 0.0
    vals = np.abs(rho[mask]) if absolute else rho[mask]
    return float(4.0 * math.pi * np.trapezoid(vals * (r[mask] ** 2), r[mask]))


def symmetrize_profile_to_radial(x: np.ndarray, y: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    i0 = int(np.argmin(np.abs(x)))
    right = np.asarray(y[i0:], dtype=float)
    left = np.asarray(y[: i0 + 1], dtype=float)[::-1]
    xr = np.asarray(x[i0:], dtype=float) - float(x[i0])
    n = min(len(xr), len(left), len(right))
    return xr[:n], 0.5 * (left[:n] + right[:n])


def symmetrize_stack_to_radial(x: np.ndarray, y_stack: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    arr = np.asarray(y_stack, dtype=float)
    if arr.ndim != 2:
        raise ValueError("Expected 2D stack with shape (nframes, nx)")
    i0 = int(np.argmin(np.abs(x)))
    right = arr[:, i0:]
    left = arr[:, : i0 + 1][:, ::-1]
    xr = np.asarray(x[i0:], dtype=float) - float(x[i0])
    n = min(len(xr), left.shape[1], right.shape[1])
    return xr[:n], 0.5 * (left[:, :n] + right[:, :n])


def shifted_source_proxies(model: ModelG1D, pG: np.ndarray, pX: np.ndarray, pY: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    mp = model.mp
    Xtot = pX + model.X0
    Ytot = pY + model.Y0
    nonlinear_s = mp.s * (Xtot ** 3 - model.X0 ** 3)
    nonlinear_xy = (Xtot ** 2 * Ytot - model.X0 ** 2 * model.Y0)
    rho_g_proxy = -mp.q * pG + mp.g * pX
    rho_y_proxy = mp.b * pX - mp.u * pY - nonlinear_xy + nonlinear_s
    return rho_g_proxy, rho_y_proxy


def solver_stack_to_component_frames(model: ModelG1D, sol) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    nx = len(model.x)
    G_frames = sol.y[:nx, :].T.copy()
    X_frames = sol.y[nx:2 * nx, :].T.copy()
    Y_frames = sol.y[2 * nx:3 * nx, :].T.copy()
    return G_frames, X_frames, Y_frames


def compute_sqk_proxy_metrics(
    model: ModelG1D,
    sol,
    pG: np.ndarray,
    pX: np.ndarray,
    pY: np.ndarray,
    neutron_length_scale_m_per_unit: float | None = None,
) -> dict:
    r, pG_r = symmetrize_profile_to_radial(model.x, pG)
    _, pX_r = symmetrize_profile_to_radial(model.x, pX)
    _, pY_r = symmetrize_profile_to_radial(model.x, pY)

    phi_main = pX_r if float(np.max(np.abs(pX_r))) >= float(np.max(np.abs(pY_r))) else pY_r
    lambda_sim = sqk_estimate_lambda0(r, phi_main)
    r_core = sqk_first_core_boundary(r, phi_main)
    shell_err = shell_spacing_error_radial(r, phi_main)

    core_mask = r <= r_core
    outer_mask = r >= max(0.65 * r[-1], r[-1] - max(2.5 * lambda_sim if np.isfinite(lambda_sim) else 0.0, 0.0))
    if np.count_nonzero(outer_mask) < 5:
        outer_mask = r >= 0.8 * r[-1]

    amp = max(float(np.max(np.abs(pX_r))), float(np.max(np.abs(pY_r))), 1.0e-30)
    core_bias_x = float(np.mean(pX_r[core_mask])) if np.count_nonzero(core_mask) else float("nan")
    core_bias_y = float(np.mean(pY_r[core_mask])) if np.count_nonzero(core_mask) else float("nan")
    outer_bias_x = float(np.mean(pX_r[outer_mask])) if np.count_nonzero(outer_mask) else float("nan")
    outer_bias_y = float(np.mean(pY_r[outer_mask])) if np.count_nonzero(outer_mask) else float("nan")

    rho_g_proxy, rho_y_proxy = shifted_source_proxies(model, pG_r, pX_r, pY_r)
    q_core_proxy = integrate_spherical_proxy(r, rho_y_proxy, r_core, absolute=False)
    q_abs_core_proxy = integrate_spherical_proxy(r, rho_y_proxy, r_core, absolute=True)
    sg_core_proxy = integrate_spherical_proxy(r, rho_g_proxy, r_core, absolute=False)

    if np.isfinite(lambda_sim) and lambda_sim > 0.0:
        phi_y_avg = sqk_moving_average_by_units(r, pY_r, window_units=max(lambda_sim, r[1] - r[0]))
        r_fit = max(2.0 * r_core, 2.0 * lambda_sim)
    else:
        phi_y_avg = pY_r.copy()
        r_fit = max(2.0 * r_core, r[len(r) // 4])
    a_fit, b_fit, tail_rel_error = sqk_fit_a_over_r_plus_b(r, phi_y_avg, r_fit)
    q_far_proxy = 4.0 * math.pi * model.mp.dy * a_fit if np.isfinite(a_fit) else float("nan")
    if np.isfinite(q_far_proxy) and abs(q_far_proxy) > 1.0e-30 and abs(q_core_proxy) > 1.0e-30:
        charge_consistency = abs(math.log(abs(q_core_proxy) / abs(q_far_proxy)))
    else:
        charge_consistency = 1.0

    proton_charge_bias_error = (
        max(0.0, -core_bias_y) + max(0.0, +core_bias_x)
    ) / amp

    if neutron_length_scale_m_per_unit is not None and np.isfinite(neutron_length_scale_m_per_unit):
        length_scale_m_per_unit = float(neutron_length_scale_m_per_unit)
        length_scale_source = "neutron-anchor"
    elif np.isfinite(lambda_sim) and lambda_sim > 0.0:
        length_scale_m_per_unit = PROTON_COMPTON_WAVELENGTH_M / lambda_sim
        length_scale_source = "proton-fallback"
    else:
        length_scale_m_per_unit = float("nan")
        length_scale_source = "unavailable"

    proton_lambda_m = lambda_sim * length_scale_m_per_unit if np.isfinite(lambda_sim) and np.isfinite(length_scale_m_per_unit) else float("nan")
    proton_lambda_error_frac = abs(proton_lambda_m - PROTON_COMPTON_WAVELENGTH_M) / PROTON_COMPTON_WAVELENGTH_M if np.isfinite(proton_lambda_m) else float("nan")

    charge_scale_c_per_proxy = E_CHARGE / abs(q_core_proxy) if abs(q_core_proxy) > 1.0e-30 else float("nan")
    active_mass_scale_kg_per_proxy = (
        M_ACTIVE_PER_Q_BROWN_SI * charge_scale_c_per_proxy * abs(q_core_proxy) / abs(sg_core_proxy)
        if np.isfinite(charge_scale_c_per_proxy) and abs(sg_core_proxy) > 1.0e-30 else float("nan")
    )

    stability_error = 0.0
    if sol is not None and getattr(sol, "y", None) is not None and getattr(sol.y, "ndim", 0) == 2 and sol.y.shape[1] >= 2:
        G_frames, X_frames, Y_frames = solver_stack_to_component_frames(model, sol)
        _, G_r_stack = symmetrize_stack_to_radial(model.x, G_frames)
        _, X_r_stack = symmetrize_stack_to_radial(model.x, X_frames)
        _, Y_r_stack = symmetrize_stack_to_radial(model.x, Y_frames)
        u_now = np.concatenate([G_r_stack[-1], X_r_stack[-1], Y_r_stack[-1]])
        u_prev = np.concatenate([G_r_stack[-2], X_r_stack[-2], Y_r_stack[-2]])
        stability_error = float(np.linalg.norm(u_now - u_prev) / (np.linalg.norm(u_now) + 1.0e-30))

    sign_penalty = 0.0 if q_core_proxy > 0.0 else (1.0 + abs(q_core_proxy))
    score_sqk_proxy = (
        0.25 * proton_charge_bias_error
        + 0.20 * tail_rel_error
        + 0.15 * shell_err
        + 0.15 * charge_consistency
        + 0.10 * (proton_lambda_error_frac if np.isfinite(proton_lambda_error_frac) else 1.0)
        + 0.10 * stability_error
        + 0.05 * sign_penalty
    )

    return {
        "sqk_lambda_sim": float(lambda_sim) if np.isfinite(lambda_sim) else float("nan"),
        "sqk_r_core_sim": float(r_core),
        "sqk_shell_spacing_error": float(shell_err),
        "sqk_core_bias_x": float(core_bias_x),
        "sqk_core_bias_y": float(core_bias_y),
        "sqk_outer_bias_x": float(outer_bias_x),
        "sqk_outer_bias_y": float(outer_bias_y),
        "sqk_q_core_proxy": float(q_core_proxy),
        "sqk_q_abs_core_proxy": float(q_abs_core_proxy),
        "sqk_sg_core_proxy": float(sg_core_proxy),
        "sqk_q_far_proxy": float(q_far_proxy) if np.isfinite(q_far_proxy) else float("nan"),
        "sqk_charge_consistency": float(charge_consistency),
        "sqk_tail_rel_error": float(tail_rel_error),
        "sqk_proton_charge_bias_error": float(proton_charge_bias_error),
        "sqk_stability_error": float(stability_error),
        "sqk_length_scale_m_per_unit": float(length_scale_m_per_unit) if np.isfinite(length_scale_m_per_unit) else float("nan"),
        "sqk_length_scale_source": length_scale_source,
        "sqk_proton_lambda_m": float(proton_lambda_m) if np.isfinite(proton_lambda_m) else float("nan"),
        "sqk_proton_lambda_error_frac": float(proton_lambda_error_frac) if np.isfinite(proton_lambda_error_frac) else float("nan"),
        "sqk_charge_scale_c_per_proxy": float(charge_scale_c_per_proxy) if np.isfinite(charge_scale_c_per_proxy) else float("nan"),
        "sqk_active_mass_scale_kg_per_proxy": float(active_mass_scale_kg_per_proxy) if np.isfinite(active_mass_scale_kg_per_proxy) else float("nan"),
        "score_sqk_proxy": float(score_sqk_proxy),
    }


# -----------------------------------------------------------------------------
# Output helpers
# -----------------------------------------------------------------------------


def write_csv(path: str, rows: list[dict], fieldnames: list[str]) -> None:
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            writer.writerow(row)


def make_summary_plot(path: str, x: np.ndarray, target_rho: np.ndarray, best_pY: np.ndarray, best_row: dict) -> None:
    targ_rho_n = normalized(target_rho)
    best_rho_n = normalized(best_pY)
    targ_surface_n = normalized((x ** 2) * target_rho)
    best_surface_n = normalized((x ** 2) * best_pY)

    fig, axes = plt.subplots(2, 1, figsize=(9, 8), sharex=True)

    axes[0].plot(x, targ_rho_n, label="Kelly-style proton target (normalized)")
    axes[0].plot(x, best_rho_n, label="Best SQK pY profile (normalized)")
    axes[0].axhline(0.0, linewidth=0.8)
    axes[0].axvline(0.0, linewidth=0.8)
    axes[0].set_ylabel("normalized profile")
    axes[0].set_title("Direct profile comparison")
    axes[0].grid(True, alpha=0.25)
    axes[0].legend()

    axes[1].plot(x, targ_surface_n, label="Kelly-style target  x²ρ(x)")
    axes[1].plot(x, best_surface_n, label="Best SQK  x²pY(x)")
    axes[1].axhline(0.0, linewidth=0.8)
    axes[1].axvline(0.0, linewidth=0.8)
    axes[1].set_xlabel("x [arbitrary solver fm-like units]")
    axes[1].set_ylabel("normalized surface profile")
    axes[1].set_title("Mirrored surface-profile comparison")
    axes[1].grid(True, alpha=0.25)
    axes[1].legend()

    text = (
        f"rank score = {best_row.get('rank_score', best_row['score_total']):.4f}\n"
        f"kelly={best_row['score_total']:.4f}, sqk={best_row.get('score_sqk_proxy', float('nan')):.4f}, combined={best_row.get('score_total_combined', float('nan')):.4f}\n"
        f"dy={best_row['dy']}, b={best_row['b']}, g={best_row['g']}\n"
        f"amp={best_row['amp']}, sx={best_row['sx']}, st={best_row['st']}, Tseed={best_row['Tseed']}\n"
        f"pY_core={best_row['pY_core']:.6g}, Qproxy={best_row['Qproxy_int_pYdx']:.6g}, FWHM={best_row['pY_fwhm_abs']:.6g}"
    )
    axes[0].text(0.02, 0.98, text, transform=axes[0].transAxes, va="top",
                 bbox=dict(boxstyle="round,pad=0.35", alpha=0.12))

    fig.suptitle("Batch search for a proton-like 1D Model G profile")
    fig.tight_layout(rect=(0, 0, 1, 0.97))
    fig.savefig(path, dpi=220, bbox_inches="tight")
    plt.close(fig)


# -----------------------------------------------------------------------------
# Main driver
# -----------------------------------------------------------------------------


def main() -> None:
    parser = argparse.ArgumentParser(description="Batch-search for a proton-like 1D Model G profile")
    parser.add_argument("--outdir", default="./model_g_proton_batch_search_out_1b", help="Output folder")
    #parser.add_argument("--outdir", default="/mnt/data/model_g_proton_batch_search_out", help="Output folder")
    parser.add_argument("--L", type=float, default=20.0)
    parser.add_argument("--nx", type=int, default=51)
    parser.add_argument("--tfinal", type=float, default=8.0)
    parser.add_argument("--max-step", type=float, default=0.1)
    parser.add_argument("--rtol", type=float, default=1e-4)
    parser.add_argument("--atol", type=float, default=1e-6)
    parser.add_argument("--nframes", type=int, default=30)
    parser.add_argument("--sign", type=int, default=-1)
    parser.add_argument("--a", type=float, default=14.0)
    parser.add_argument("--dx", type=float, default=1.0)
    parser.add_argument("--p", type=float, default=1.0)
    parser.add_argument("--q", type=float, default=1.0)
    parser.add_argument("--s", type=float, default=0.0)
    parser.add_argument("--u", type=float, default=0.0)
    parser.add_argument("--v", type=float, default=0.0)
    parser.add_argument("--w", type=float, default=0.0)
    parser.add_argument("--dy", default="9.5,10.5,12.0", help="Comma list")
    parser.add_argument("--b", default="27,28,29", help="Comma list")
    parser.add_argument("--g", default="0.09,0.10,0.11", help="Comma list")
    parser.add_argument("--amp", default="0.9,1.0,1.1", help="Comma list")
    parser.add_argument("--sx", default="0.9,1.0,1.1", help="Comma list")
    parser.add_argument("--st", default="1.5", help="Comma list")
    parser.add_argument("--Tseed", default="3.0", help="Comma list")
    parser.add_argument("--topk", type=int, default=20)
    parser.add_argument("--rank-by", default="combined", choices=["kelly", "sqk", "combined"],
                        help="How to rank candidates: original Kelly score, SQK proxy score, or a weighted combination.")
    parser.add_argument("--sqk-weight", type=float, default=0.35,
                        help="Weight of SQK proxy score in combined ranking. 0 keeps pure Kelly ranking; 1 keeps pure SQK proxy ranking.")
    parser.add_argument("--neutron-length-scale-m-per-unit", type=float, default=None,
                        help="Optional neutron-branch length scale anchor in metres per simulation unit. If omitted, proton Compton wavelength fallback is used.")
    args = parser.parse_args()

    os.makedirs(args.outdir, exist_ok=True)

    gp = GridParams(L=args.L, nx=args.nx, Tfinal=args.tfinal, max_step=args.max_step, rtol=args.rtol, atol=args.atol, dense=False)

    dy_vals = parse_float_list(args.dy)
    b_vals = parse_float_list(args.b)
    g_vals = parse_float_list(args.g)
    amp_vals = parse_float_list(args.amp)
    sx_vals = parse_float_list(args.sx)
    st_vals = parse_float_list(args.st)
    tseed_vals = parse_float_list(args.Tseed)

    # Build target on the same x-grid used by the solver.
    x_ref = np.linspace(-gp.L / 2.0, gp.L / 2.0, int(gp.nx))
    target_rho = rho_from_GE_kelly(np.abs(x_ref), G_Ep_kelly, MASS_P)

    rows: list[dict] = []
    best: dict | None = None
    best_pY: np.ndarray | None = None

    combos = list(itertools.product(dy_vals, b_vals, g_vals, amp_vals, sx_vals, st_vals, tseed_vals))
    t0 = time.time()

    for n, (dy, b, g, amp, sx, st, Tseed) in enumerate(combos, start=1):
        mp = ModelParams(a=args.a, b=b, dx=args.dx, dy=dy, p=args.p, q=args.q, g=g, s=args.s, u=args.u, v=args.v, w=args.w)
        sp = SeedParams(sign=args.sign, amp=amp, sx=sx, st=st, Tseed=Tseed, nseeds=1)

        row = {
            "dy": dy,
            "b": b,
            "g": g,
            "amp": amp,
            "sx": sx,
            "st": st,
            "Tseed": Tseed,
            "solver_success": False,
            "solver_message": "",
            "score_sqk_proxy": float("nan"),
            "score_total_combined": float("nan"),
        }

        try:
            model = ModelG1D(mp, gp, sp)
            sol = model.run(nframes=args.nframes)
            pG, pX, pY = model.unpack(sol.y[:, -1])
            diag = model.diagnostics(sol.y[:, -1])
            score = score_against_proton_target(model.x, pY, target_rho)
            sqk_proxy = compute_sqk_proxy_metrics(
                model,
                sol,
                pG,
                pX,
                pY,
                neutron_length_scale_m_per_unit=args.neutron_length_scale_m_per_unit,
            )
            row.update(diag)
            row.update(score)
            row.update(sqk_proxy)
            sqk_weight = min(max(float(args.sqk_weight), 0.0), 1.0)
            row["score_total_combined"] = float((1.0 - sqk_weight) * row["score_total"] + sqk_weight * row["score_sqk_proxy"])
            row.update({
                "solver_success": bool(sol.success),
                "solver_message": str(sol.message),
                "nfev": int(getattr(sol, "nfev", -1)),
                "njev": int(getattr(sol, "njev", -1)),
                "nlu": int(getattr(sol, "nlu", -1)),
            })
            if args.rank_by == "kelly":
                rank_score = row["score_total"]
            elif args.rank_by == "sqk":
                rank_score = row["score_sqk_proxy"]
            else:
                rank_score = row["score_total_combined"]
            row["rank_score"] = float(rank_score)
            if best is None or row["rank_score"] < best["rank_score"]:
                best = row.copy()
                best_pY = pY.copy()
        except Exception as exc:
            row.update({
                "score_total": 1e9,
                "score_rho_rmse": 1e9,
                "score_surface_rmse": 1e9,
                "penalty_negative_lobes": 1e9,
                "penalty_core_sign": 1e9,
                "penalty_charge_sign": 1e9,
                "penalty_fwhm_rel": 1e9,
                "score_sqk_proxy": 1e9,
                "score_total_combined": 1e9,
                "rank_score": 1e9,
                "pY_core": float("nan"),
                "pX_core": float("nan"),
                "pG_core": float("nan"),
                "Qproxy_int_pYdx": float("nan"),
                "pY_peak_abs": float("nan"),
                "pY_fwhm_abs": float("nan"),
                "polarity_label": "ERROR",
                "solver_message": repr(exc),
            })
        rows.append(row)

        if n == 1 or n % 20 == 0 or n == len(combos):
            print(f"[{n:4d}/{len(combos)}] elapsed={time.time() - t0:6.1f}s best_rank_score={best['rank_score'] if best else float('nan'):.5f}")

    rows.sort(key=lambda r: r["rank_score"])
    top_rows = rows[: max(1, int(args.topk))]

    all_fieldnames = [
        "rank_score", "score_total_combined", "score_total", "score_sqk_proxy", "score_rho_rmse", "score_surface_rmse",
        "penalty_negative_lobes", "penalty_core_sign", "penalty_charge_sign", "penalty_fwhm_rel",
        "dy", "b", "g", "amp", "sx", "st", "Tseed",
        "pY_core", "pX_core", "pG_core", "Qproxy_int_pYdx", "pY_peak_abs", "pY_fwhm_abs", "polarity_label",
        "sqk_lambda_sim", "sqk_r_core_sim", "sqk_shell_spacing_error", "sqk_core_bias_x", "sqk_core_bias_y",
        "sqk_outer_bias_x", "sqk_outer_bias_y", "sqk_q_core_proxy", "sqk_q_abs_core_proxy", "sqk_sg_core_proxy",
        "sqk_q_far_proxy", "sqk_charge_consistency", "sqk_tail_rel_error", "sqk_proton_charge_bias_error",
        "sqk_stability_error", "sqk_length_scale_m_per_unit", "sqk_length_scale_source",
        "sqk_proton_lambda_m", "sqk_proton_lambda_error_frac", "sqk_charge_scale_c_per_proxy",
        "sqk_active_mass_scale_kg_per_proxy",
        "solver_success", "solver_message", "nfev", "njev", "nlu"
    ]

    all_csv = os.path.join(args.outdir, "all_runs.csv")
    top_csv = os.path.join(args.outdir, "top_candidates.csv")
    plot_png = os.path.join(args.outdir, "best_candidate_vs_kelly_proton.png")
    best_npz = os.path.join(args.outdir, "best_candidate_profiles.npz")
    best_sqk_json = os.path.join(args.outdir, "best_candidate_sqk_proxy.json")
    summary_txt = os.path.join(args.outdir, "summary.txt")

    write_csv(all_csv, rows, all_fieldnames)
    write_csv(top_csv, top_rows, all_fieldnames)

    if best is not None and best_pY is not None:
        np.savez_compressed(
            best_npz,
            x=x_ref,
            target_rho=target_rho,
            best_pY=best_pY,
            best_surface=(x_ref ** 2) * best_pY,
            target_surface=(x_ref ** 2) * target_rho,
        )
        with open(best_sqk_json, "w", encoding="utf-8") as jf:
            json.dump({k: v for k, v in best.items() if k.startswith("sqk_") or k in {"rank_score", "score_total_combined", "score_total", "score_sqk_proxy"}}, jf, indent=2)
        make_summary_plot(plot_png, x_ref, target_rho, best_pY, best)

    with open(summary_txt, "w", encoding="utf-8") as f:
        f.write("Model G 1D proton-like batch search summary\n")
        f.write("======================================\n\n")
        f.write(f"Total runs: {len(rows)}\n")
        f.write(f"Elapsed seconds: {time.time() - t0:.2f}\n\n")
        f.write("Fixed parameters\n")
        f.write(f"  a={args.a}, dx={args.dx}, p={args.p}, q={args.q}, s={args.s}, u={args.u}, v={args.v}, w={args.w}, sign={args.sign}\n")
        f.write(f"  L={args.L}, nx={args.nx}, Tfinal={args.tfinal}, max_step={args.max_step}, rtol={args.rtol}, atol={args.atol}\n")
        f.write(f"  rank_by={args.rank_by}, sqk_weight={args.sqk_weight}, sqk_module_available={HAVE_SQK_MODULE}\n")
        f.write(f"  neutron_length_scale_m_per_unit={args.neutron_length_scale_m_per_unit}\n\n")
        f.write("Scanned lists\n")
        f.write(f"  dy={dy_vals}\n  b={b_vals}\n  g={g_vals}\n  amp={amp_vals}\n  sx={sx_vals}\n  st={st_vals}\n  Tseed={tseed_vals}\n\n")
        if best is not None:
            f.write("Best candidate\n")
            for key in [
                "rank_score", "score_total_combined", "score_total", "score_sqk_proxy",
                "score_rho_rmse", "score_surface_rmse",
                "dy", "b", "g", "amp", "sx", "st", "Tseed",
                "pY_core", "Qproxy_int_pYdx", "pY_peak_abs", "pY_fwhm_abs", "polarity_label",
                "sqk_lambda_sim", "sqk_r_core_sim", "sqk_q_core_proxy", "sqk_q_far_proxy",
                "sqk_charge_consistency", "sqk_tail_rel_error", "sqk_proton_charge_bias_error",
                "sqk_length_scale_m_per_unit", "sqk_length_scale_source",
                "sqk_proton_lambda_m", "sqk_proton_lambda_error_frac",
                "sqk_charge_scale_c_per_proxy", "sqk_active_mass_scale_kg_per_proxy"
            ]:
                f.write(f"  {key} = {best[key]}\n")
            f.write("\nInterpretation\n")
            f.write("  rank_score is the quantity actually used for ranking, based on --rank-by.\n")
            f.write("  score_total is the original Kelly-shape proton fit; score_sqk_proxy is the new SQK proxy-calibration score.\n")
            f.write("  score_total_combined blends those using --sqk-weight.\n")
            f.write("  The SQK proxy block uses the shifted GUI-equation source terms as charge-like and G-like source proxies, then estimates a proton-tail a/r fit, charge scale, and Brown-style active-mass scale.\n")

    print("\nSearch complete.")
    print(f"Output directory: {args.outdir}")
    print(f"All runs CSV:     {all_csv}")
    print(f"Top candidates:   {top_csv}")
    print(f"Best plot PNG:    {plot_png}")
    print(f"Best NPZ:         {best_npz}")
    print(f"Best SQK JSON:    {best_sqk_json}")
    print(f"Summary text:     {summary_txt}")

    if best is not None:
        print("\nBest candidate:")
        for key in ["rank_score", "score_total_combined", "score_total", "score_sqk_proxy", "dy", "b", "g", "amp", "sx", "st", "Tseed", "pY_core", "Qproxy_int_pYdx", "sqk_q_core_proxy", "sqk_proton_lambda_error_frac", "polarity_label"]:
            print(f"  {key}: {best[key]}")


if __name__ == "__main__":
    main()
