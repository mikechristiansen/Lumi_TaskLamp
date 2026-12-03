#!/bin/bash
# Regenerate printable control-board STLs. usage: regen_control_stl.sh <scratch dir with pv venv>
set -e
S=${1:?scratch dir}; R=$(cd "$(dirname "$0")/../../.." && pwd)
K=/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli
export KICAD10_3DMODEL_DIR=/Applications/KiCad/KiCad.app/Contents/SharedSupport/3dmodels
cd $S
sed -e 's#\${KICAD10_3DMODEL_DIR}/Inductor_SMD.3dshapes/L_6.3x6.3_H3.step#'$R'/hardware/kicad/libs/3rdparty/stand-in/inductor_6.3x6.3x3.wrl#' \
    -e 's#\${KICAD10_3DMODEL_DIR}/Fuse.3dshapes/Fuse_1812_4532Metric.step#'$R'/hardware/kicad/libs/3rdparty/stand-in/fuse_1812.wrl#' \
    -e 's#SOT-89-5.step#SOT-89-3.step#' $R/hardware/kicad/lumi-control/lumi-control.kicad_pcb > fit.kicad_pcb
REFS=$(grep -o '(property "Reference" "[A-Z]*[0-9]*"' fit.kicad_pcb | sed 's/.*"Reference" "//;s/"//' | grep -v '^J\|^TP\|^H\|^MH' | sort -u | paste -sd, -)
$K pcb export stl fit.kicad_pcb -o ctl_parts.stl --no-board-body --component-filter "$REFS" --user-origin 0x0mm -D KICAD8_3RD_PARTY=$R/hardware/kicad/libs/3rdparty --force >/dev/null
$K pcb export stl fit.kicad_pcb -o ctl_board.stl --board-only --user-origin 0x0mm --force >/dev/null
$S/pv/bin/python $R/hardware/kicad/tools/stl_union.py ctl_board.stl ctl_parts.stl $R/mechanical/lumi-control-with-parts.stl | tail -1
$S/pv/bin/python - <<P
import trimesh
b=trimesh.load('ctl_board.stl'); b.apply_translation([-b.bounds[0][0],-b.bounds[1][1],0]); b.fill_holes(); trimesh.repair.fix_normals(b)
b.export('$R/mechanical/lumi-control-board-only.stl'); print('board', b.is_watertight, b.bounds.round(2).tolist())
P
