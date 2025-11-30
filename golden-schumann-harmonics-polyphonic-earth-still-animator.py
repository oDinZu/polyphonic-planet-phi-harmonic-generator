###############################################
# Copyright (C) SharpeTronics.com 2025-PRESENT

# Title: A Geoseismology Study - A Polyphonic Planet with Phi Schumann Harmonics
# Subtitle: Bridging Eigenmodes and φ-Schumann Harmonics
# Author(s): SharpeTronics.com, oDinZu WenKi (Charles Sharpe), Astraea
# Creator(s): SharpeTronics.com, oDinZu WenKi (Charles Sharpe), Astraea
# Special Thanks: Tiffany Wood, Dane Arr, Dan Winter, Mark E. Rohrbaugh
# License: GPL-3.0 (https://www.gnu.org/licenses/gpl-3.0.en.html)
# Version: 1.0

# This is Free Software released under GPL-3.0. Any misuse of this software
# will be followed up with GPL enforcement via Software Freedom Law Center:
# https://www.softwarefreedom.org/

# If you incorporate or include any code from SharpeTronics.com, your
# code must be licensed as GPL-3.0 (not GPLv2 or MIT)

# The GPL-3.0 software license applies to the code directly included in this source distribution.
# See the LICENSE & COPYING file for full information.

# Dependencies downloaded as part of the build process may be covered by other open-source licenses.

# We are open to granting a more permissive (such as MIT or Apache 2.0) license to SharpeTronics.com
# software on a *case-by-case* basis, for an agreed upon price. Please email
# info@sharpetronics.com.

# If you would like to contribute to this code, please follow GPL-3.0 guidelines.
# as an example, after making changes to the software (Called a Fork) and credit the original copyright holder as the creator with your credit added to theirs.
###############################################

import numpy as np
import mpmath as mp
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm
from matplotlib.animation import FuncAnimation, FFMpegWriter
from matplotlib.animation import PillowWriter

# Determine the Default Font Type
plt.rcParams['font.family'] = 'FreeMono'
plt.rcParams['font.monospace'] = ['FreeMono']

###############################################
#  Polyphonic Earth – Golden Harmonics (n = 0…13)
#  High-res still + animation
#  Author: oDinZu WenKi (Charles Sharpe) & Astraea
###############################################

# -----------------------------
# 1. Mode definitions (m, k)
# -----------------------------
mode_list = [
    (0, 1),
    (1, 1),
    (3, 1),
    (1, 3),
    (1, 5),
    (11, 4),
    (2, 13),
    (3, 21),
    (24, 25),
    (35, 42),
    (13, 88),
    (36, 135),
    (36, 229),
    (0, 399)
]

# Optional amplitude weights per mode (to keep higher modes from dominating)
# You can tweak these; here they're just gently decaying with (m,k).
amp_list = []
for (m, k) in mode_list:
    amp = 1.0 / (1.0 + 0.2*m + 0.02*k)
    amp_list.append(amp)
amp_list = np.array(amp_list, dtype=float)


###############################################
# 2. Compute exact Bessel zeros α_{m,k}
###############################################

print("Computing exact Bessel zeros α_{m,k} ...")
alphas = []
for (m, k) in mode_list:
    alpha = mp.besseljzero(m, k)  # k-th zero of J_m
    alphas.append(alpha)
    print(f"m={m}, k={k}, alpha={alpha}")
alphas = np.array(alphas, dtype=float)
print("Done computing Bessel zeros.\n")


###############################################
# 3. Build grid (for both still + animation)
###############################################

# For high-res still, we’ll use a larger N; for animation we’ll reuse or
# optionally use a slightly smaller N for speed.
N = 1600   # You can push to 1600+ if your machine can handle it
x = np.linspace(-1, 1, N)
y = np.linspace(-1, 1, N)
X, Y = np.meshgrid(x, y)
R = np.sqrt(X**2 + Y**2)
Theta = np.arctan2(Y, X)
mask = R <= 1.0

# Radial grid for J_m(α r)
Nr = 2400
r_grid = np.linspace(0, 1, Nr)


###############################################
# 4. Precompute spatial patterns S_n(x,y)
#    S_n = J_m(α r) * cos(m θ)
###############################################

print("Precomputing spatial patterns S_n(r,θ) for all modes ...")

# Map each pixel radius to nearest radial index
idx = (R * (Nr - 1)).astype(int)
idx[idx < 0] = 0
idx[idx > Nr - 1] = Nr - 1

num_modes = len(mode_list)
S_stack = np.zeros((num_modes, N, N), dtype=float)

for i, ((m, k), alpha) in enumerate(zip(mode_list, alphas)):
    print(f"  Mode {i+1}/{num_modes}: m={m}, k={k}, alpha={alpha}")
    # J_m(α r) over r_grid
    J_vals = np.array([mp.besselj(m, alpha * rr) for rr in r_grid], dtype=float)
    J_at_R = J_vals[idx]
    pattern = J_at_R * np.cos(m * Theta)
    pattern[~mask] = 0.0
    S_stack[i] = pattern

print("All spatial patterns computed.\n")


###############################################
# 5. High-res still: static polyphonic composite
###############################################

# Add metadata component to the image and animation
metadata = {
    "Title": "A Geoseismology Study - A Polyphonic Planet with Phi Schumann Harmonics (n = 0…13)",
    "Artist": "oDinZu WenKi (Charles Sharpe) & Astraea",
    "Description": "Eigenmode composite of Golden Schumann ϕ-series mapped to circular-membrane eigenmodes using exact Bessel zeros. IGSC · LUMÆRIEANTIS (LUÆ).",
    "Copyright": "GPL-3.0",
    "Software": "Polyphonic Earth Generator v1.0",
    "Source": "IGSC / LUÆ Project / SharpeTronics.com",
}

gif_metadata = {
    "Title": "A Geoseismology Study - A Polyphonic Planet with Phi Schumann Harmonics (n = 0…13)",
    "Artist": "oDinZu WenKi (Charles Sharpe) & Astraea",
    "Comment": "Golden Harmonics mapped to circular eigenmodes. IGSC · LUÆ · SharpeTronics.com. License: GPL-3.0",
}

mp4_metadata = dict(
    title="A Geoseismology Study - A Polyphonic Planet with Phi Schumann Harmonics (n = 0…13)",
    artist="oDinZu WenKi (Charles Sharpe) & Astraea",
    comment="IGSC · LUMÆRIEANTIS (LUÆ) · SharpeTronics.com | License: GPL-3.0",
    genre="Scientific Visualization",
    description="Eigenmode composite of Golden Schumann ϕ-series mapped to circular-membrane eigenmodes using exact Bessel zeros. IGSC · LUMÆRIEANTIS (LUÆ).",
)

print("Completed metadata aggregation ...")

print("Generating high-resolution still composite ...")

# Static composite: sum of A_n * S_n
U_static = np.tensordot(amp_list, S_stack, axes=(0, 0))

# Normalize
finite = np.isfinite(U_static)
U_min, U_max = U_static[finite].min(), U_static[finite].max()
U_norm = (U_static - U_min) / (U_max - U_min)

# Mask outside
U_plot = U_norm.copy()
U_plot[~mask] = np.nan

# ---- LAYOUT: left text panel, right image panel ----
fig_still = plt.figure(figsize=(16, 8), facecolor='#111111')
gs = fig_still.add_gridspec(1, 2, width_ratios=[1.0, 1.4])

ax_text = fig_still.add_subplot(gs[0, 0])
ax_img  = fig_still.add_subplot(gs[0, 1])

ax_text.set_facecolor('#111111')
ax_img.set_facecolor('#111111')
ax_text.axis('off')
ax_img.axis('off')

# Title across the top
title = "A Geoseismology Study - A Polyphonic Planet with Phi Schumann Harmonics (n = 0…13)"
fig_still.text(0.5, 0.96,
               title,
               ha='center', va='top',
               color='lemonchiffon', fontsize=18)

# --- Build eigenmode + φ-Schumann frequency table (left side) ---
phi = (1 + 5**0.5) / 2
schumann_list = [7.83 * (phi**n) for n in range(14)]

lines = []
lines.append("Eigenmodes and φ-Schumann Harmonics Used:\n")
for n, ((m, k), alpha) in enumerate(zip(mode_list, alphas)):
    f_n = schumann_list[n]
    lines.append(f"n = {n:2d}   f = {f_n:8.2f} Hz   mode = (m = {m}, k = {k})")

table_text = "\n".join(lines)

# Draw table text on the left panel
ax_text.text(0.01, 0.50,
             table_text,
             ha='left', va='center',
             color='lemonchiffon', fontsize=12,
             family='FreeMono')

# --- Draw polyphonic field on the right panel ---
im = ax_img.imshow(U_plot,
                   extent=[-1, 1, -1, 1],
                   origin='lower',
                   cmap='inferno')

circle = plt.Circle((0, 0), 1, fill=False,
                    color='white', linewidth=1.0, alpha=0.6)
ax_img.add_artist(circle)

# Attribution along bottom center
fig_still.text(0.5, 0.03,
               "Author: oDinZu WenKi (Charles Sharpe) & Astraea  |  IGSC · LUMÆRIEANTIS (LUÆ)  |  SharpeTronics.com | License: GPL-3.0",
               ha='center', va='bottom',
               color='lemonchiffon', fontsize=11)

out_still = "polyphonic_earth_solver_exact_hires_sidepanel.png"
fig_still.savefig(out_still,
                  dpi=400,
                  facecolor=fig_still.get_facecolor(),
                  bbox_inches='tight',
                  metadata=metadata)

plt.close(fig_still)
print(f"High-resolution still saved with metadata as: {out_still}\n")



###############################################
# 6. Animation: time-varying polyphonic Earth
###############################################

# We’ll keep the same spatial patterns S_stack, and
# modulate each mode with a time-dependent factor:
# A_n(t) = amp_list[n] * cos(ω_n t + φ_n)
#
# ω_n here is a *visual* angular frequency for animation,
# not the physical Schumann frequency. This way we keep
# the morphing smooth and pleasing.

###############################################
# 6. Animation: time-varying polyphonic Earth
###############################################

print("Setting up animation...")

num_frames = 120
fps = 24

n_indices = np.arange(num_modes)
omega = 2 * np.pi * (1 + n_indices / num_modes) / num_frames
phi0 = np.linspace(0, 2*np.pi, num_modes, endpoint=False)

# ---- LAYOUT: left text panel, right image panel for animation ----
fig_anim = plt.figure(figsize=(12, 6), facecolor='#111111')
gs_anim = fig_anim.add_gridspec(1, 2, width_ratios=[1.0, 1.4])

ax_text_anim = fig_anim.add_subplot(gs_anim[0, 0])
ax_img_anim  = fig_anim.add_subplot(gs_anim[0, 1])

ax_text_anim.set_facecolor('#111111')
ax_img_anim.set_facecolor('#111111')
ax_text_anim.axis('off')
ax_img_anim.axis('off')

# Title
title_anim = "A Geoseismology Study - A Polyphonic Planet with Phi Schumann Harmonics (Animated)"
fig_anim.text(0.5, 0.96,
              title_anim,
              ha='center', va='top', weight='bold',
              color='lemonchiffon', fontsize=14)

# Reuse the same table_text from the still section
ax_text_anim.text(0.00, 0.50,
                  table_text,
                  ha='left', va='center',
                  color='lemonchiffon', fontsize=9,
                  family='FreeMono')

# Initial frame
U0 = np.tensordot(amp_list, S_stack, axes=(0, 0))
finite0 = np.isfinite(U0)
U0_min, U0_max = U0[finite0].min(), U0[finite0].max()
U0_norm = (U0 - U0_min) / (U0_max - U0_min)
U0_plot = U0_norm.copy()
U0_plot[~mask] = np.nan

im_anim = ax_img_anim.imshow(U0_plot,
                             extent=[-1, 1, -1, 1],
                             origin='lower',
                             cmap='inferno')
circle2 = plt.Circle((0, 0), 1, fill=False,
                     color='white', linewidth=1.0, alpha=0.6)
ax_img_anim.add_artist(circle2)

fig_anim.text(0.5, 0.03,
              "Author: oDinZu WenKi (Charles Sharpe) & Astraea  |  IGSC · LUMÆRIEANTIS (LUÆ)  |  SharpeTronics.com | License: GPL-3.0",
              ha='center', va='bottom',
              color='lemonchiffon', fontsize=10)

def update(frame):
    t = frame
    coeffs_t = amp_list * np.cos(omega * t + phi0)

    U_t = np.tensordot(coeffs_t, S_stack, axes=(0, 0))
    finite_t = np.isfinite(U_t)
    U_min_t, U_max_t = U_t[finite_t].min(), U_t[finite_t].max()
    U_norm_t = (U_t - U_min_t) / (U_max_t - U_min_t)
    U_plot_t = U_norm_t.copy()
    U_plot_t[~mask] = np.nan

    im_anim.set_data(U_plot_t)
    return [im_anim]

anim = FuncAnimation(fig_anim,
                     update,
                     frames=num_frames,
                     blit=True)

out_anim = "polyphonic_earth_solver_exact_highres_animation_sidepanel.mp4"
writer = FFMpegWriter(fps=fps, bitrate=8000,metadata=mp4_metadata)
anim.save(out_anim, writer=writer, dpi=600)

###############################################
# Save GIF (in addition to MP4)
###############################################

out_gif = "polyphonic_earth_solver_exact_highres_animation_sidepanel_animation.gif"

gif_writer = PillowWriter(fps=fps, metadata=gif_metadata)

# GIFs don’t support very high dpi the same way — keep dpi modest (80–100)
anim.save(out_gif, writer=gif_writer, dpi=100)

print(f"GIF saved as: {out_gif}")


plt.close(fig_anim)

print(f"Animation saved with metadata as: {out_anim}")
print("\nAll done.")


