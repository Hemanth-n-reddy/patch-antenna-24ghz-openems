import os
import numpy as np
import matplotlib.pyplot as plt
from CSXCAD import CSXCAD
from openEMS.openEMS import openEMS
from openEMS.physical_constants import C0, EPS0

Sim_Path = os.path.join(os.getcwd(), 'sim_data')
os.makedirs(Sim_Path, exist_ok=True)
SHOW_3D_GEOMETRY = False
RUN_SIMULATION   = True

# Antenna Geometry (mm) - Rogers RO4350B
unit = 1e-3
patch_W = 40.95
patch_L = 28.85
feed_W  = 3.28
inset_L = 10.5
inset_G = 1.0

sub_W   = 70.0
sub_L   = 70.0
sub_h   = 1.524
sub_epsR = 3.66
sub_tanD = 0.0037

f0 = 2.4e9
fc = 0.8e9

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

# Ground Plane & Substrate
copper.AddBox([-sub_L/2, -sub_W/2, 0], [sub_L/2, sub_W/2, 0], priority=10)
substrate.AddBox([-sub_L/2, -sub_W/2, 0], [sub_L/2, sub_W/2, sub_h], priority=1)

# Inset-Fed Patch + 50-Ohm Feed Line
copper.AddBox([-patch_L/2 + inset_L, -patch_W/2, sub_h],
              [ patch_L/2,            patch_W/2, sub_h], priority=10)
copper.AddBox([-patch_L/2, -patch_W/2, sub_h],
              [-patch_L/2 + inset_L, -(feed_W/2 + inset_G), sub_h], priority=10)
copper.AddBox([-patch_L/2,  (feed_W/2 + inset_G), sub_h],
              [-patch_L/2 + inset_L,  patch_W/2, sub_h], priority=10)
copper.AddBox([-sub_L/2, -feed_W/2, sub_h],
              [-patch_L/2 + inset_L, feed_W/2, sub_h], priority=10)

# 50-Ohm Lumped Port
port = FDTD.AddLumpedPort(1, 50.0,
                          [-sub_L/2, -feed_W/2, 0],
                          [-sub_L/2,  feed_W/2, sub_h],
                          'z', excite=1.0, priority=20)

# Mesh
SimBox = np.array([150, 150, 100])
mesh.AddLine('x', [-SimBox[0]/2, -sub_L/2, -patch_L/2, -patch_L/2 + inset_L, patch_L/2, sub_L/2, SimBox[0]/2])
mesh.AddLine('y', [-SimBox[1]/2, -sub_W/2, -patch_W/2, -(feed_W/2 + inset_G), -feed_W/2,
                   feed_W/2, (feed_W/2 + inset_G), patch_W/2, sub_W/2, SimBox[1]/2])
mesh.AddLine('z', [-SimBox[2]/2, 0, sub_h/3, 2*sub_h/3, sub_h, SimBox[2]/2])

max_res = C0 / (f0 + fc) / unit / 20.0
mesh.SmoothMeshLines('all', max_res, 1.4)

nf2ff = FDTD.CreateNF2FFBox()

if SHOW_3D_GEOMETRY:
    CSX_file = os.path.join(Sim_Path, 'patch_24ghz.xml')
    CSX.Write2XML(CSX_file)
    os.system(f'AppCSXCAD "{CSX_file}"')

if RUN_SIMULATION:
    FDTD.Run(Sim_Path, cleanup=True)

# Post-Processing
f = np.linspace(1.8e9, 3.0e9, 601)
port.CalcPort(Sim_Path, f)

s11 = port.uf_ref / port.uf_inc
s11_dB = 20.0 * np.log10(np.abs(s11))
vswr = (1 + np.abs(s11)) / (1 - np.abs(s11))

idx_min = np.argmin(s11_dB)
f_res = f[idx_min]
print(f"\nResonant Frequency : {f_res/1e9:.3f} GHz")
print(f"Minimum S11        : {s11_dB[idx_min]:.2f} dB")
print(f"VSWR at Resonance  : {vswr[idx_min]:.2f}")

plt.figure(figsize=(8, 4.5))
plt.plot(f/1e9, s11_dB, 'b-', linewidth=2, label='S11 (dB)')
plt.axhline(-10, color='r', linestyle='--', label='-10 dB Bandwidth Limit')
plt.title(f'2.4 GHz Patch Antenna Return Loss (Resonance: {f_res/1e9:.3f} GHz)')
plt.xlabel('Frequency (GHz)')
plt.ylabel('S11 (dB)')
plt.ylim([-30, 0])
plt.grid(True)
plt.legend()
plt.tight_layout()
plt.savefig('s11_plot.png', dpi=300)

theta = np.arange(-180.0, 180.0, 2.0)
nf2ff_res = nf2ff.CalcNF2FF(Sim_Path, f_res, theta, [0, 90], center=[0, 0, sub_h*unit])
Dmax_dBi = 10 * np.log10(nf2ff_res.Dmax[0])
print(f"Peak Directivity   : {Dmax_dBi:.2f} dBi")

E_norm = 20 * np.log10(nf2ff_res.E_norm[0] / np.max(nf2ff_res.E_norm[0])) + Dmax_dBi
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
plt.savefig('radiation_pattern.png', dpi=300)
plt.show()
