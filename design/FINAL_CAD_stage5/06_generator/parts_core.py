"""Part record, hole registry, materials."""
from dataclasses import dataclass, field
from typing import Optional
import cadquery as cq

DENS = {  # g/cm3
    "Al 5052-H32": 2.68, "Al 6063-T6": 2.70, "cast acrylic (PMMA)": 1.19, "PETG": 1.27, "TPU 95A": 1.21,
    "mild steel": 7.85, "stainless A2": 7.95, "brass": 8.50, "rubber+ABS": 1.10, "steel": 7.85,
}

@dataclass
class Part:
    name: str                 # unique instance name
    group: str                # assembly sub-tree
    kind: str                 # laser-cut | printed | shell | workshop | tube | purchased | fastener | optional
    material: str
    colour: tuple
    shape: cq.Shape
    bom: str                  # BOM line key (identical parts share it)
    mass_g: Optional[float] = None   # given (purchased) mass; None = volume x density x fill
    fill: float = 1.0
    moving: Optional[str] = None     # 'pan' | 'tilt'
    note: str = ""
    allow: tuple = ()          # names (prefixes) this part may touch/overlap by design (threads, press fits)

    def mass(self):
        if self.mass_g is not None:
            return self.mass_g
        return self.shape.Volume() / 1000.0 * DENS.get(self.material, 1.0) * self.fill

HOLES = {"bottom": [], "mid": [], "upper": [], "head": [], "lid": []}

def hole(plate, hid, x, z, dia, kind, fastener, purpose, cutter, note=""):
    HOLES[plate].append(dict(id=hid, x=round(x, 2), z=round(z, 2), dia=dia, kind=kind, fastener=fastener,
                             purpose=purpose, cutter=cutter, note=note))

COL = dict(
    alu=(0.78, 0.79, 0.81), acrylic=(0.80, 0.90, 0.95), petg=(0.95, 0.55, 0.15), petg_dark=(0.22, 0.23, 0.25),
    steel=(0.45, 0.46, 0.48), zinc=(0.70, 0.71, 0.74), brass=(0.80, 0.65, 0.30), screw=(0.70, 0.71, 0.73),
    black=(0.08, 0.08, 0.09), rubber=(0.10, 0.10, 0.11), rim=(0.92, 0.80, 0.15), pcb=(0.05, 0.35, 0.15),
    white=(0.95, 0.95, 0.93), shell=(0.94, 0.94, 0.92), silver=(0.75, 0.77, 0.80), teal=(0.10, 0.65, 0.70),
    dark=(0.18, 0.19, 0.21), glass=(0.05, 0.08, 0.15), red=(0.85, 0.10, 0.10), foam=(0.20, 0.20, 0.22),
)
