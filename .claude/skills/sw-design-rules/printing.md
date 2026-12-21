# 3D printing (FDM)

Format: **rule** - *why* - [source, date, confidence]. Values marked `starting value` are defaults until the person who prints
confirms or corrects them for their printer and material: please correct them here.

## Walls and infill
- Walls at least 1.2 mm (two or three perimeters); thin features below that print unreliably. [2026-12-17, starting value]
- Infill is a slicer setting, not a model feature: model solid, state the intended infill in the send README (e.g. 30 %).
  A 3 mm wall is effectively solid from the perimeters alone. [2026-12-17, agreed]

## Voids and support
- No fully enclosed voids: they trap support material and add weight for nothing. Fill or open them. [2026-12-17, measured on the demo]
- Flat undersides facing down away from the bed are overhangs: they need (removable) support, so choose the print orientation when
  designing, and say it in the README. [2026-12-17, starting value]

## Holes and fits
- Printed holes come out slightly undersize; a clearance hole for a bolt needs the clearance size (M4: 4.3 / 4.5) or a drill pass.
  [starting value - to confirm per printer]
- Parts that slide onto each other need a gap: 0.5 mm per side worked on the demo cap sides, 1 mm on top. [2026-12-17, starting value]
- Add a small lead-in chamfer (0.5 x 45°) to parts that are pressed into a pocket. [2026-12-18, starting value]

## Send
- Every printed part gets its own STL in mm, named by part, plus quantity in the README. A missing part (spacers) cost a print cycle
  on the demo. [2026-12-17, measured]
