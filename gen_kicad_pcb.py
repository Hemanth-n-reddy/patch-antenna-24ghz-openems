import os

os.makedirs("kicad_pcb", exist_ok=True)
cx, cy = 100.0, 100.0

sub_L, sub_W = 70.0, 70.0
L, W = 28.85, 40.95
Wf, y0, g = 3.28, 10.50, 1.00

pts = [
    (-sub_L/2, -Wf/2),
    (-L/2 + y0, -Wf/2),
    (-L/2 + y0, -(Wf/2 + g)),
    (-L/2, -(Wf/2 + g)),
    (-L/2, -W/2),
    ( L/2, -W/2),
    ( L/2,  W/2),
    (-L/2,  W/2),
    (-L/2,  (Wf/2 + g)),
    (-L/2 + y0,  (Wf/2 + g)),
    (-L/2 + y0,  Wf/2),
    (-sub_L/2,  Wf/2),
]
patch_pts = " ".join(f"(xy {cx + x:.3f} {cy + y:.3f})" for x, y in pts)

gx0, gx1 = cx - sub_L/2 + 0.2, cx + sub_L/2 - 0.2
gy0, gy1 = cy - sub_W/2 + 0.2, cy + sub_W/2 - 0.2
gnd_pts = f"(xy {gx0:.3f} {gy0:.3f}) (xy {gx1:.3f} {gy0:.3f}) (xy {gx1:.3f} {gy1:.3f}) (xy {gx0:.3f} {gy1:.3f})"

vias = "\n".join(
    f'  (via (at {cx - sub_L/2 + dx:.2f} {cy + dy:.2f}) (size 0.8) (drill 0.4) (layers "F.Cu" "B.Cu") (net 2))'
    for dx in (1.0, 2.2, 3.4) for dy in (-3.65, 3.65)
)

pcb = f'''(kicad_pcb (version 20221018) (generator pcbnew)
  (general (thickness 1.524))
  (paper "A4")
  (layers
    (0 "F.Cu" signal)
    (31 "B.Cu" signal)
    (34 "B.Paste" user)
    (35 "F.Paste" user)
    (36 "B.SilkS" user "B.Silkscreen")
    (37 "F.SilkS" user "F.Silkscreen")
    (38 "B.Mask" user)
    (39 "F.Mask" user)
    (44 "Edge.Cuts" user)
    (48 "B.Fab" user)
    (49 "F.Fab" user)
  )
  (setup
    (stackup
      (layer "F.SilkS" (type "Top Silk Screen"))
      (layer "F.Mask" (type "Top Solder Mask") (thickness 0.01))
      (layer "F.Cu" (type "copper") (thickness 0.035))
      (layer "dielectric 1" (type "core") (thickness 1.524) (material "Rogers RO4350B") (epsilon_r 3.66) (loss_tangent 0.0037))
      (layer "B.Cu" (type "copper") (thickness 0.035))
      (layer "B.Mask" (type "Bottom Solder Mask") (thickness 0.01))
      (layer "B.SilkS" (type "Bottom Silk Screen"))
      (copper_finish "ENIG")
    )
    (pad_to_mask_clearance 0)
  )
  (net 0 "")
  (net 1 "RF_IN")
  (net 2 "GND")
  (footprint "RF:SMA_EdgeLaunch_60mil" (layer "F.Cu")
    (at {cx - sub_L/2:.3f} {cy:.3f})
    (fp_text reference "J1" (at 2.5 -6.5) (layer "F.SilkS") (effects (font (size 1 1) (thickness 0.15))))
    (fp_text value "SMA_50Ohm_Edge" (at 2.5 6.5) (layer "F.Fab") (effects (font (size 1 1) (thickness 0.15))))
    (pad "1" smd rect (at 2.1 0) (size 4.2 1.8) (layers "F.Cu" "F.Paste" "F.Mask") (net 1 "RF_IN"))
    (pad "2" smd rect (at 2.1 -3.65) (size 4.2 2.2) (layers "F.Cu" "F.Paste" "F.Mask") (net 2 "GND"))
    (pad "2" smd rect (at 2.1 3.65) (size 4.2 2.2) (layers "F.Cu" "F.Paste" "F.Mask") (net 2 "GND"))
    (pad "2" smd rect (at 2.1 -3.65) (size 4.2 2.2) (layers "B.Cu" "B.Paste" "B.Mask") (net 2 "GND"))
    (pad "2" smd rect (at 2.1 3.65) (size 4.2 2.2) (layers "B.Cu" "B.Paste" "B.Mask") (net 2 "GND"))
  )
{vias}
  (gr_rect (start {cx - sub_L/2:.3f} {cy - sub_W/2:.3f}) (end {cx + sub_L/2:.3f} {cy + sub_W/2:.3f}) (stroke (width 0.15) (type solid)) (fill none) (layer "Edge.Cuts"))
  (gr_poly (pts {patch_pts}) (stroke (width 0) (type solid)) (fill solid) (layer "F.Mask"))
  (gr_text "2.4 GHz Patch | RO4350B h=1.524mm | Z0=50 Ohm" (at {cx:.1f} {cy + sub_W/2 - 4.0:.1f} 0) (layer "F.SilkS") (effects (font (size 1.2 1.2) (thickness 0.2))))
  (zone (net 1) (net_name "RF_IN") (layer "F.Cu") (hatch edge 0.5)
    (connect_pads yes (clearance 0.2))
    (min_thickness 0.1)
    (fill (thermal_gap 0.5) (thermal_bridge_width 0.5))
    (polygon (pts {patch_pts}))
  )
  (zone (net 2) (net_name "GND") (layer "B.Cu") (hatch edge 0.5)
    (connect_pads yes (clearance 0.2))
    (min_thickness 0.1)
    (fill (thermal_gap 0.5) (thermal_bridge_width 0.5))
    (polygon (pts {gnd_pts}))
  )
)
'''

with open("kicad_pcb/patch_24ghz.kicad_pcb", "w") as f:
    f.write(pcb)
print("Generated kicad_pcb/patch_24ghz.kicad_pcb")
