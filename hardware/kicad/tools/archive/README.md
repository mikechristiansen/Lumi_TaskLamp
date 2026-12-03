# Archived generator scripts

These scripts produced the first draft of the schematics and PCBs (`gen_sch.py`, `gen_strip_sch.py`, `gen_strip_pcb.py`, `symlib.py`, `bom_overrides.py`, `patch_expansion_sch.py`, `gen_pcb.py`, `board_template.kicad_pcb`).

**Do not run them over the current projects.** The boards have since been hand-edited, routed and verified in KiCad, and re-running a generator would overwrite that work. The KiCad files in `hardware/kicad/lumi-control/` and `hardware/kicad/lumi-neopixel-strip/` are the source of truth. The scripts also assume they live in `tools/`, so their relative paths no longer resolve from here. They are kept only as a record of how the first draft was made.
