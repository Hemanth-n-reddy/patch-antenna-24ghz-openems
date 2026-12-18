import os
import numpy as np
import matplotlib.pyplot as plt
from CSXCAD import CSXCAD
from openEMS.openEMS import openEMS
from openEMS.physical_constants import C0, EPS0

Sim_Path = os.path.join(os.getcwd(), 'sim_data')
os.makedirs('plots', exist_ok=True)

# Locked Final Geometry (mm) - Rogers RO4350B (h = 1.524 mm)
unit = 1e-3
patch_W = 40.95
patch_L = 28.85
feed_W  = 3.28
inset_L = 10.5
inset_G = 1.0

sub_W, sub_L, sub_h = 70.0, 70.0, 1.524
sub_epsR, sub_tanD = 3.66, 0.0037
f0, fc = 2.4e9, 0.8e9

# Rebuild matching FDTD / NF2FF objects to read sim_data/
FDTD = openEMS(NrTS=30000, EndCriteria=1e-4)
FDTD.SetGaussExcite(f0, fc)
FDTD.SetBoundaryCond(['MUR', 'MUR', 'MUR', 'MUR', 'MUR', 'MUR'])

CSX = CSXCAD.ContinuousStructure()
FDTD.SetCSX(CSX)
mesh = CSX.GetGrid()
mesh.SetDeltaUnit(unit)

sub_kappa = 2 * np.pi * f0 * EPS0 * sub_epsR * sub_tanD
substrate = CSX.AddMaterial('RO4350B', epsilon=sub_epsR, kappa=sub_kappa)
copper = CSX.AddMetal('Copper')

copper.AddBox([-sub_L/2, -sub_W/2, 0], [sub_L/2, sub_W/2, 0], priority=10)
substrate.AddBox([-sub_L/2, -sub_W/2, 0], [sub_L/2, sub_W/2, sub_h], priority=1)
copper.AddBox([-patch_L/2 + inset_L, -patch_W/2, sub_h], [patch_L/2, patch_W/2, sub_h], priority=10)
copper.AddBox([-patch_L/2, -patch_W/2, sub_h], [-patch_L/2 + inset_L, -(feed_W/2 + inset_G), sub_h], priority=10)
copper.AddBox([-patch_L/2, (feed_W/2 + inset_G), sub_h], [-patch_L/2 + inset_L, patch_W/2, sub_h], priority=10)
copper.AddBox([-sub_L/2, -feed_W/2, sub_h], [-patch_L/2 + inset_L, feed_W/2, sub_h], priority=10)

port = FDTD.AddLumpedPort(1, 50.0,
                          [-sub_L/2, -feed_W/2, 0],
                          [-sub_L/2,  feed_W/2, sub_h],
                          'z', excite=1.0, priority=20)

SimBox = np.array([150, 150, 100])
mesh.AddLine('x', [-SimBox[0]/2, -sub_L/2, -patch_L/2, -patch_L/2 + inset_L, patch_L/2, sub_L/2, SimBox[0]/2])
mesh.AddLine('y', [-SimBox[1]/2, -sub_W/2, -patch_W/2, -(feed_W/2 + inset_G), -feed_W/2,
                   feed_W/2, (feed_W/2 + inset_G), patch_W/2, sub_W/2, SimBox[1]/2])
mesh.AddLine('z', [-SimBox[2]/2, 0, sub_h/3, 2*sub_h/3, sub_h, SimBox[2]/2])
mesh.SmoothMeshLines('all', C0 / (f0 + fc) / unit / 20.0, 1.4)

nf2ff = FDTD.CreateNF2FFBox()

# --- 1. Port Analysis (1 MHz resolution) ---
f = np.linspace(1.8e9, 3.0e9, 1201)
port.CalcPort(Sim_Path, f)

s11 = port.uf_ref / port.uf_inc
s11_dB = 20.0 * np.log10(np.abs(s11))
vswr = (1.0 + np.abs(s11)) / (1.0 - np.abs(s11))

idx_min = np.argmin(s11_dB)
f_res = f[idx_min]
idx_24 = np.argmin(np.abs(f - 2.4e9))

below_10 = f[s11_dB <= -10.0]
f_low, f_high = below_10[0], below_10[-1]
bw_mhz = (f_high - f_low) / 1e6
fbw_pct = 100.0 * (f_high - f_low) / f_res

# --- 2. Export Touchstone .s1p ---
with open('patch_24ghz.s1p', 'w') as fp:
    fp.write('! 2.4 GHz Inset-Fed Microstrip Patch Antenna (Rogers RO4350B, h=1.524 mm)\n')
    fp.write('! Simulated in openEMS FDTD (W=40.95 mm, L=28.85 mm, inset_L=10.5 mm)\n')
    fp.write('# GHz S RI R 50\n')
    for fi, si in zip(f, s11):
        fp.write(f'{fi/1e9:.6f} {si.real: .8e} {si.imag: .8e}\n')

# --- 3. Far-Field Pattern at Actual f_res ---
theta = np.arange(-180.0, 180.0, 2.0)
nf2ff_res = nf2ff.CalcNF2FF(Sim_Path, f_res, theta, [0, 90], center=[0, 0, sub_h*unit])
Dmax_dBi = 10.0 * np.log10(nf2ff_res.Dmax[0])
E_norm = 20.0 * np.log10(nf2ff_res.E_norm[0] / np.max(nf2ff_res.E_norm[0])) + Dmax_dBi

idx_0 = np.argmin(np.abs(theta - 0.0))
idx_180 = np.argmin(np.abs(theta - (-180.0)))
fb_ratio = E_norm[idx_0, 0] - E_norm[idx_180, 0]

print("\n=== FINAL 2.4 GHz PATCH ANTENNA SUMMARY ===")
print(f"Resonant Frequency   : {f_res/1e9:.3f} GHz")
print(f"Min S11 at Resonance : {s11_dB[idx_min]:.2f} dB (VSWR: {vswr[idx_min]:.2f})")
print(f"S11 at 2.400 GHz     : {s11_dB[idx_24]:.2f} dB (VSWR: {vswr[idx_24]:.2f})")
print(f"-10 dB Bandwidth     : {bw_mhz:.1f} MHz ({f_low/1e9:.3f} - {f_high/1e9:.3f} GHz, {fbw_pct:.2f}%)")
print(f"Peak Directivity     : {Dmax_dBi:.2f} dBi")
print(f"Front-to-Back Ratio  : {fb_ratio:.1f} dB")
print("Exported             : patch_24ghz.s1p & plots/*.png\n")

# --- 4. Plot 1: S11 Return Loss ---
plt.figure(figsize=(8, 4.5))
plt.plot(f/1e9, s11_dB, 'b-', linewidth=2, label='S11 (dB)')
plt.axhline(-10, color='r', linestyle='--', label='-10 dB Limit')
plt.axvspan(f_low/1e9, f_high/1e9, color='green', alpha=0.12, label=f'-10 dB BW: {bw_mhz:.1f} MHz')
plt.title(f'2.4 GHz Patch Antenna Return Loss (Resonance: {f_res/1e9:.3f} GHz, Min S11: {s11_dB[idx_min]:.1f} dB)')
plt.xlabel('Frequency (GHz)')
plt.ylabel('S11 (dB)')
plt.ylim([-35, 0])
plt.grid(True)
plt.legend()
plt.tight_layout()
plt.savefig('plots/s11_return_loss.png', dpi=300)
plt.close()

# --- 5. Plot 2: VSWR ---
plt.figure(figsize=(8, 4.5))
plt.plot(f/1e9, vswr, 'm-', linewidth=2, label='VSWR')
plt.axhline(2.0, color='r', linestyle='--', label='VSWR = 2.0 Limit')
plt.title(f'VSWR vs Frequency (Min VSWR: {vswr[idx_min]:.2f} at {f_res/1e9:.3f} GHz)')
plt.xlabel('Frequency (GHz)')
plt.ylabel('VSWR')
plt.xlim([2.1, 2.7])
plt.ylim([1.0, 6.0])
plt.grid(True)
plt.legend()
plt.tight_layout()
plt.savefig('plots/vswr_plot.png', dpi=300)
plt.close()

# --- 6. Plot 3: Smith Chart (2.2 - 2.6 GHz) ---
fig, ax = plt.subplots(figsize=(6, 6))
t = np.linspace(0, 2*np.pi, 400)
ax.plot(np.cos(t), np.sin(t), 'k-', linewidth=1.2)
ax.axhline(0, color='gray', linewidth=0.7)
for r in [0.2, 0.5, 1.0, 2.0, 5.0]:
    cx, rad = r / (r + 1.0), 1.0 / (r + 1.0)
    ax.plot(cx + rad*np.cos(t), rad*np.sin(t), color='lightgray', linewidth=0.8)
r_vals = np.linspace(0, 50, 400)
for x in [0.2, 0.5, 1.0, 2.0, 5.0]:
    for sgn in [1, -1]:
        z = r_vals + 1j * (sgn * x)
        g = (z - 1) / (z + 1)
        ax.plot(g.real, g.imag, color='lightgray', linewidth=0.8)

mask = (f >= 2.2e9) & (f <= 2.6e9)
ax.plot(s11[mask].real, s11[mask].imag, 'b-', linewidth=2, label='S11 (2.2 - 2.6 GHz)')
ax.plot(s11[idx_24].real, s11[idx_24].imag, 'ro', markersize=7, label='2.400 GHz')
ax.set_aspect('equal')
ax.set_xlim([-1.1, 1.1])
ax.set_ylim([-1.1, 1.1])
ax.axis('off')
ax.set_title('Input Impedance Smith Chart (Z0 = 50 Ohm)')
ax.legend(loc='lower right')
plt.tight_layout()
plt.savefig('plots/smith_chart.png', dpi=300)
plt.close()

# --- 7. Plot 4: Radiation Pattern at Actual f_res ---
plt.figure(figsize=(6, 6))
ax = plt.subplot(111, polar=True)
ax.plot(np.deg2rad(theta), E_norm[:, 0], linewidth=2, label='E-plane (XZ)')
ax.plot(np.deg2rad(theta), E_norm[:, 1], '--', linewidth=2, label='H-plane (YZ)')
ax.set_theta_zero_location('N')
ax.set_theta_direction(-1)
ax.set_ylim([-20, 10])
ax.set_title(f'Radiation Pattern at {f_res/1e9:.3f} GHz (Peak: {Dmax_dBi:.1f} dBi)')
ax.legend(loc='lower right')
plt.tight_layout()
plt.savefig('plots/radiation_pattern.png', dpi=300)
plt.close()
