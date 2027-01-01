# MODELING LESSONS - what we learned building 3D forms on the original drawings

Own file for the modelling work (user 2026-11-10: 'vielleicht brauchen wir auch eine eigene Lessons fuer die Modellierungen?'). Read it before building or
changing a model; add every new lesson at the end of its section with the date. The models themselves and their game references: `MODELS.md`.
General project lessons stay in `landstalker/docs/LESSONS.md`.

## 1. Goal and standard (user decisions)
- **ARMS ONLY IN NATURAL ANGLES, standing model AND every frame of a clip** (user 2026-12-22, 'da haben wir oefter ein Problem'): shoulder, upper arm, elbow,
  forearm and wrist stay within what a body can do, and every part SITS on the one before it. Run `remake/lib/joints.py` `check_arm` in every figure recipe (static:
  it stops the build; clips: `stop=False` for every frame), then look at each hand from four sides close up BEFORE the user sees it. Build outwards: shoulder ->
  elbow -> wrist -> hand -> grip -> weapon. Never place the grip first and never turn the hand square to the handle without turning the forearm: the orc's hand
  sat 25 degrees off and beside the arm that way. A clip that brings its own rig measures the same angles there (`arm_angles`, recipes/nigel/moves01.py).
- Every form is measured EXACTLY on the drawing ('ungefaehr reicht nicht', 2026-11-08) and its GEOMETRY is close to the final remake version right away;
  materials can come later ('sonst gehen wir ueber alles mehrmals drueber', 2026-11-10). The light uses that same geometry.
- Show the user clay previews (game view + turned 60 / 120 / 180 degrees) and wait for the OK before the next model. One model at a time.
- Record every model in `MODELS.md` (game reference: rooms, cells, blocks, reference window; code; fit numbers; state; open points).
- Massan character scale (user decision, 2026-12-20). Adults match Nigel, children are half his standing height. Measure the evaluated skin from sole to crown in Stand at frame 1, ignoring held props. Use `recipes/figure_height.py` for the shared targets. Bake the factor into vertices, rest bones and animated translations together. Check the exported GLB at unit scale.

### Adult village and town residents in the Tamaki mix (2026-12-28)

- Start from the resident's sprite for silhouette, palette, job and clothing. Use the character drawing where one exists. Compare with the current Nigel, Duke and Kayla studies in [the model register](MODELS.md#tamaki-mix-studies). Keep village and town residents in the same visual style. Vary faces, hair and clothing details by individual, age and occupation.
- Match the adults to **two stacked crates**. Each crate is 16 model units high. Check 32 units from the soles to the highest hair in the first evaluated `Stand` frame, excluding props. Use the same floor, camera and zoom for everyone. This target covers ordinary standing adults. Keep the existing scale for children, other species and seated variants.
- Compare the whole silhouette with Nigel before polishing the face. Keep the smaller adult head, slope the shoulders down from the neck and balance the width of sleeves, torso, arms and hips together. Check the hands against the waist. The two red-haired examples have different builds. Fit each new sprite individually.
- At a sleeveless armhole, carry the upper arm inside the cloth and blend the inner shoulder towards the chest bone. Check both shoulders from the back and in both extremes of Walk. Fit the brow to the final forehead after changing the slope of the face. Part of the dwarf's brow disappeared into the skin when the old depth was kept.
- Model the brow, bridge of the nose, cheekbones, jaw and chin as connected planes. Keep the eyes almond-shaped with a readable upper lid and a restrained expression. Use gentle cheek shading. Group the hair in unequal, tapering locks with a clear part, an overlap at the ear root and highlights following the curve. Inspect the crown from above.
- Carry the skin from under the jaw into the chest. Build the garment opening, exposed skin and trim on one outline. Blend the skin weights from chest to head. Check the profile and both sides for steps, gaps and strips of cloth across the throat. Remove the baked shadow when removing a collar.
- Starved or spotted cheeks have TWO causes (user 2026-12-28): the hollow below the cheekbone, and skin full of small dents, each with a shadow of its own. Take colour, form and cast shadow apart first (NURFARBE / OHNE / LICHT of `recipes/tamaki/zeige.sh`). Fill the hollow, then smooth form and normals of cheeks, jaw and forehead; eyes, nose and mouth stay sharp (`nach.py skin`).
- Children: two thirds of the height of two stacked crates = 21.33 units, soles to hair in the first `Stand` frame (user 2026-12-28: 'kinder generell 2/3 groesse von 2 kisten aufeinander'); adults 32. `recipes/tamaki/kinder.py` sets it on the root node.
- Look at the THROAT from close by (user 2026-12-28: 'ein falscher Kragen durch das Hemd, ein duenner Strich'): the shirts are shut above like a lid, its rim crosses the neck as a thin line. Skin goes over it from chest into neck, the hem of the V runs on round the neck.
- A scarf or collar lies ON the neck and the shoulders, it is not a hoop with air behind it (the cook, same day): roll it round the neck in two or three folds, lower in front, and tie it.
- Front hair laid straight back from the brow reads as a pompadour with teeth, whatever the number of locks (the sailor, three tries): give every cut a PARTING and let the locks fall from it to the sides.
- BEFORE a figure is rebuilt look at its sprite, large, from the front and from behind (`landstalker/tools/romsprite.py`, graphic numbers in `recipes/townsfolk.py`, palette by entity type): the older model may be wrong (the hair band of Woman_Brown, 2026-12-28).
- Pattern of a cloth (stripes, hems of another colour) is CUT INTO the cloth, never a cord laid on it (user 2026-12-28: 'schauen wie draufgesetzt aus statt Teil des Stoffs'): `woven()` in `recipes/tamaki/kind.py` splits the faces along the edge and gives them the other colour; take the painted shadow of the old cord out too.
- Locks that run over the crown to a knot need their own facing direction in the MIDDLE of their way; facing the brow, they turn dark at the back of the head.
- No gap between locks may show the cap below in ANOTHER colour: on the old woman it read as the headscarf still lying under the hair (user 2026-12-28). Cap in the middle colour of the hair, locks close.
- Take the OLD CAP OUT before cutting new hair (shopkeeper, user 2026-12-28: 'die neue Frisur sitzt auf der alten Frisur'): its edge shows below the new locks and they sit like a hat. The locks grow out of the skin at the hairline; only a thin cap made from the skin itself lies below. A lock that goes round more than half the head needs `outward()` in `recipes/tamaki/haar.py` instead of one fixed facing direction.
- Grey spots in a cloth of two layers are usually not holes: the inner layer lies too close and comes through. Probe with a ray what lies there before filling anything (Lara's train, 2026-12-28); push the inner layer in.
- Steel that hangs on cloth must not take the bones of the nearest cloth point, it creases: give every row of the plate ONE smooth mean of the bones round it (`plates` in `recipes/tamaki/haar.py`).
- Glasses are measured on the finished face (ring round the iris, bridge on the nose, arms over the ears); when head or nose are reshaped they must be built anew, not bent along (Moralis, 2026-12-28).
- Thinned game models tear at their edges (Nigel's old boots): do not bend them into a new form, build the part anew from a formula (melted ellipsoids, rings cast from inside) and take the bones from the old part.
- What goes INTO something (trouser leg into a boot) needs the same bone weights as its rim at the same height, then nothing comes through at any bend; the rim must lie below the knee joint (7.5 at Nigel).
- A cap over the last ring of a loft: point its faces the same way as the rest, else it shows as a dent (the knobs on the first toe caps).
- Painted shadow of old long hair also lies on SLEEVES and backs: look at the figure from behind with NURFARBE=1.
- Keys of the face ADD UP: Nigel's clip Sleep had 'Eyes shut' and 'Resting face' at 1 together, the lids went down twice and the lashes tore over his cheeks (unseen since the clip was made). Look at every key at 0.5, at 1 and in the pairs that the clips use (`TASTE="Eyes shut=1+Gasp=1"` in `recipes/tamaki/kopf.gd`).
- An astonished mouth is a round O (user 2026-12-28: the old one was 'zu oval'), width and height nearly the same; at rest it lies just behind the skin (0.03), else it is still sunk at half way.
- Points of a lock at EQUAL distances (`even()` in `recipes/tamaki/haar.py`), else the spline swings back and the hair shows a step.
- Hair ornaments (hoop, band) are laid on AFTER the hair: measure the hair along the band, press the hair in under it, fill the hair in front of it, let the ends taper away behind the ears; a free arch floats.
- One people, one ear: Nigel and Lara share the shape (leaf with a rosy inside). Take it from his model.
- A head in the old large proportions among the new ones looks wrong whatever its hair is: bring the head to size first, then cut the hair.
- A smaller head on the old body: look at it in PROFILE. It sat too far in front on a thin straight stump (men, duke). Set it back about half a unit and loft a neck that is wide in the shoulders; what the old chin hid (bands, collars) needs a look, and a collar made for the larger head must be drawn in (Nigel).
- A single lock that stands off looks stuck on from behind (Nigel, user 2026-12-28: 'lose, allein, verloren .. separiert vom Rest'). Keep it, but give it shorter neighbours that start at the crown and swing the same way, and colour its back like the hair round it: vertex colours painted for the front are nearly brown behind.
- Judge a face in the light of the GAME, not only in the studio: a hollow under the cheekbone that looks fine there catches the shadow of the hair and reads as starved (Nigel, user 2026-12-28). And look at the back of the head first: that is what one sees while playing.
- Preserve the existing rig, clips and facial controls. Check the exported GLB in Godot in `Stand` and `Walk`, including a lifted arm and the neckline. Record triangle counts. Show the previous and proposed versions side by side, a profile and a high three-quarter view next to Nigel. Keep studies and the current game files separate until the user asks for replacement.

## 2. Measuring
- **Take the object's OWN pixels by COLOUR.** Plane A (layer A) also holds PAINTED SHADOWS of objects (church angel: dark olive 108,108,72 / 72,72,36 on the
  wall) and neighbouring parts (pedestal rims, red tops). A silhouette fit on the raw layer A mask grows into the drawn shadow (user caught it twice, 2026-11-10).
- **Look at the INNER LINES on a 1 px grid, not only the outline.** Concave details do not show in the silhouette: the knee niche of lectern / altar
  ('keine 4ecke', 2026-11-10), hoops of a barrel (read them from the grey hoop pixels per model height), lids, openings.
- **Anchor the position on a visible contact point** (the foot on the pedestal top, the waterline, a wall foot): the picture cannot tell depth from height
  (moving along the view ray (1, 1, 1) changes nothing). Without an anchor the fit wanders (church angel d -13 .. -35).
- **Measure the CARRIER first** (niche, pedestal, shelf) from its drawn corner lines when the object stands in void / blocked height-0 cells: the light treats
  void as a wall up to the room top. Church angel: niche 1 cell deep and 4 wide, pedestal 1 x 2 (first guessed 2 x 2 = wrong), data op `ground`.
- A free profile fit can prefer a WRONG shape that matches pixels better (barrel / jar top as a cone, IoU 0.994 vs flat 0.986): fix the physically right
  class first (flat top, symmetric barrel), then refine.
- Old fits made with the sampled ray method and the raw layer A mask must be REFITTED when a model goes near-final: the vase lathe was 0.965 sampled but only
  0.914 in the exact triangle projection (it included the painted floor shadow under the foot). Refit on the object's own pixels, on the half that no
  neighbour overlaps (2026-11-10).
- Find all copies of a decoration by a PICTURE MATCH against a reference copy, not by top block ids (objects against a wall get other blocks).
- The warp test aid (LANDSTALKER_WARP) does not reach every room from the test save (chapels, cellars stay black): a black shot is no result.

- Buildings that hide each other: fit ALL of them at once (scene fit, the union rendered with the view ray, `remake/tools/fit_house.py`), not one by one with masks; walls of town houses come out on the cell lines (2026-11-20).
- Walls built from repeating wall TILES (town houses): classify each 16 unit slot (window / door / plain / sign) and take the tile's geometry from one measured copy; measure only what differs (a small window) (`remake/tools/find_openings.py`, 2026-11-20).
- Ask the user to MARK what is wrong on the overlay (red lines): 'one corner' vs 'stepped corbel' could not be read from my description (church entrance, 2026-11-20).
- Log house corners: look at the drawn corner before adding protruding log ends: Massan's corners are a flush chevron (both walls' logs meet on the
  diagonal); end discs made a serrated silhouette = frayed light edges (user 2026-11-20). A hanging cloth: the window behind it is SMALL (only the dark strip
  above the cloth), the cloth hangs OUT over the sill; a big opening behind it read as a bulge (user 2026-11-20).
- Repeated wall TILES across houses (doors, round windows) can be calibrated once: measure the drawn dark / hole centroid on the new house and apply the
  offset found on an already confirmed copy (Massan round window: centroid -0.55 / -0.65 from the model centre).

- **Look at the object with BOTH planes composed (and plane B alone) before reading it** (2026-11-21, user on the dock crate shed: 'nicht alles auf der Ebene, die du dir ansiehst'): objects are split over plane A and plane B. Plane A alone showed the dock hut as an open PAVILION on three posts; composed it is a closed LOG HUT on stilts with two big dark openings (the interior and the back walls are plane B), and the crate shed is a solid crate wall under its roof. Same as the forest back rows (plants).

## 3. Fitting the shape
- **Never outside the drawing**: score = covered - 12 x outside, grow from thin rings; then nothing sticks out (the user sees every pixel that does).
- A round body that is not round about one axis (twisted robe): rings with their OWN centre and radius, fitted by moving the LEFT and RIGHT edge of each ring
  from the measured row edges (moving centre / radius separately gets stuck).
- Check the result by PROJECTING THE REAL TRIANGLES into the game picture (U = x - y + 1184, V = (x + y) / 2 - z) and counting outside / missed pixels;
  ray-march estimates differ by up to half a pixel at the edges.
- Keep every part INSIDE its carrier: the church angel's wings first swept back along the screen axis and reached into the niche's back-wall cells; the light
  then cut the wall (hard edges, user 2026-11-10). Wings parallel to the back wall fit. Check the x / y range of the mesh against the carrier.
- Fitted outline radii carry the drawing's PIXEL STEPS (ripples on a jar neck / belly); a real turned object is smooth: smooth the radii once (3-tap) and
  accept a few edge pixels (jar 0.962 -> 0.948, 4 px outside) instead of modelling the stairs (2026-11-10).
- Detail can be moved ALONG THE VIEW RAY (1, 1, 1) without changing the game picture (depth of wings, relief, lid recess) - but relief taken from the
  drawing's shading alone gives lumps, not real parts (church angel try 2026-11-10): figures need real parts (head, arms, child, folds, feathers).

- Catmull-Rom smoothing overshoots at sharp steps of a turned profile (brazier knob / foot): use it only on soft outlines (vases), linear on stepped ones.
- Drawn parts that are no geometry (flames, glows) are DON'T CARE in the silhouette check, not 'outside' (brazier: the flame between the prongs).

- COUNT the parts with the user before fitting several of them: the picture cannot tell front from back parts at the same screen offset (brazier: 2 drawn
  prongs per side were 1 front + 1 back claw; I first built 6). When the best pixel fit needs UNEQUAL parts that are equal in reality, prefer equal parts
  (a real object) and accept 1..3 % less IoU (user '1', 2026-11-10).
- The silhouette check window must be FIXED (not derived from the model's own coverage), else a model that misses a part looks better (brazier grid).
- Tubes (claws, horns, handles) need a parallel-transport frame; a fixed reference vector flips the cross-section where the tube turns steep = visible kinks.

- Joins: let a part GROW out of its carrier (lead-in points hugging the carrier's surface, half sunk in) instead of standing a capped tube on an edge;
  a widened foot makes lumps where the carrier is narrower than its rim (brazier claws, 2026-11-10).

- A notch at a SILHOUETTE CORNER can be the end-on profile of a feature that runs along the whole HIDDEN side (altar / lectern knee cove), not a cut at that
  end: ask which face the visible faces rule out (a recess on a visible face would show in its shading) (user 2026-11-10).
- Rounded edges shrink the silhouette by ~0.3 r; grow a rounded slab by that much (r 1.25 -> 0.4) so its outline stays on the drawn line.
- Do not add parts the drawing cannot show unless the user asks (lectern book ledge: 'buchleiste weg', 2026-11-10).

- FIGURES (church angel sculpt, 2026-11-10): build them from PARTS as Blender metaballs (smooth unions; negative elements carve folds), radii as SURFACE
  radii (a lone metaball shows 0.575 of its radius at threshold 0.6, stiffness 2); keep them inside the drawing by moving outside vertices WITHOUT depth
  change onto a SMOOTHED outline (blurred mask at 0.5) - a snap to the pixel cells leaves stairs. Thin parts (wings) as their own mesh with every depth
  offset (thickness, relief, cup) ALONG THE VIEW RAY (1, 1, 1): a thickness along the plane normal widens the game picture. Join wings behind the body or
  they float.

- A drawn figure need not be symmetric (church angel: the left wing ~6 lower than the mirrored right one). When the user wants a symmetric real object,
  measure the mismatch first and show it (overlay: covered / hidden behind the body / missed), then let the user choose; a symmetric remake model can
  leave the game picture, the LIGHT then keeps the exact shape (2026-11-10).
- Thin parts mirrored in 3D need their depth offsets along the PLANE NORMAL; offsets along the view ray keep the picture but make a mirrored pair look
  different from any other side (2026-11-10).
- Read the figure's small parts on the 1 px grid before modelling them and ask when unclear (hair: first long locks, then a bob, user: the hair goes
  BEHIND the statue) (2026-11-10).

- **FIGURES (statues) are not 'a few primitives fitted to the silhouette'** (2026-11-21, user on the Massan statue and the knight / Duke statue of room 31: 'das schaut nicht mal ansatzweise nach einer Baerensilhouette aus', 'der Herzog mit Schwert an der Huefte ... wie ein groesseres, schlankeres Nigel-Modell, Idle-Pose ... Scheitel'). A ring stack gave a lumpy column, ellipsoids / capsules gave a snowman and a jointed doll; the IoU (0.78 / 0.82) said nothing about whether it LOOKS like the figure, and an unbounded fit collapsed into discs and sticks. Before showing a figure: (1) identify WHAT it is (the Duke = Nigel's idle pose, not a striding knight; ask the user if unsure), (2) look at the clay preview next to the drawing at the same size and judge it honestly by eye, (3) a figure needs a sculpt approach like the church angel (own head, hair, limbs in the pose of a known character), not primitives. IoU is a check for the outline only.

- **A named character is not a villager with other clothes** (2026-12-22, Friday: user finds model02 (Codex) clearly better than model01 (Claude), 'die runden Augen haben vielleicht fuer die Dorfbewohner gepasst, aber fuer Friday gar nicht'). Both rendered with the same light and camera, numbers read off those pictures:
  - PROPORTION first: count heads on the reference before the first vertex. Drawings about 6 heads, model02 4.9, model01 2.8 (that was Nigel's 3.1 house style). A big ball head makes every face a baby.
  - EYES: the size in the face is nearly the same in both; the SHAPE differs. model01 1.24 : 1 with a whole round iris and white around it = surprised doll. model02 1.57 : 1, almond, outer corner up, thick upper lash with a wing, iris CUT by the upper lid, tall pupil = sly. Lids as shells on real eyeballs pull the opening towards round: draw the lid curves first, then fit the ball behind them.
  - EXPRESSION from few signs that agree: both inner brow ends down, narrow crooked mouth, ONE fang. model01 mixed raised brow, wide laugh, two fangs, blush discs, two glints = cute.
  - SILHOUETTE as drawn: long ears standing free of the hair, slim horns, wing arm rising from the shoulder and a long flat outer sail, tail in a big S in front of the legs. model01 hid the ears in a helmet of hair, had thick horns and short wings.
  - HAIR: few big asymmetric locks with a direction (one swept strand, one over the brow), not a ring of equal petals.
  - SURFACE: matt (roughness 0.77) with shading painted into the colour; model01's shiny hair (0.42) looked like plastic.
  - A correction ('cheekier', 'hollow cheeks') was answered with MORE detail on the wrong base; when two rounds do not fix a face, go back to proportion and eye shape. Put the reference face crop NEXT to the render every round (same size).
  - model02 is not finished either: visible ring at the shoulder where the arm is stuck on, lumpy back hair, no rig, no blink (eyes are patches on the skin). model01 has rig, blink and the backpack scene.

- **Big drawn rock faces / mountains over void (2026-11-27, room 503):** the wall FOOT is the game's barrier ($4F) line, the TOP is the drawn outline: extrude the outline along the view ray (1, 1, 1), z = (x + y) / 2 - Vsil(U), so every top point projects onto the silhouette (seen edge-on, no visible top face) and each front face ends exactly at the drawn top edge. Measure Vsil per picture column (topmost drawn pixel); straight stretches are exact lines (503: V = 623 - U / 2 = a face top at z 336). Per-cell heights cannot do this (jagged fronts = daylight bands).

- Animated clothing (2026-12-20, Massan and Gumi). Separate decorative rings cut through the skirt when the knees lifted. Assign the border colours to consecutive rows of the same mesh so the cloth and trim share weights. Give the belt its own material to keep recolouring it from changing the freckles and paw pads.

- (2026-12-31) Cave walls in 583. Matching the average colour left a leaf pattern when yellow covered whole separate facets. Tie moss to the upward slopes of larger rock planes. Compare both wall directions from the play camera. Carry the floor UVs onto the rounded lip before unwrapping down the side.

- (2026-12-31) Inspect the whole way out of a cave. The floor is loaded again for the short extension beyond the door and for nearby rock. Apply the same paint on each load and read the active material. Paint the inner faces of arches after cutting the opening.

- (2026-12-31) Judge cliffs in the complete scene. At the forest sign (515) the user preferred the old wall and dotted path together. Deeply outlined rock stood apart from the ground and large smooth slabs looked blurry. Keep the old outdoor paint.

## 4. Light side effects (every model is also a light shape)
- A shape under or next to a FLAME moves the flame light (its position comes from the view ray of the flame's picture centre): check the light list
  (LANDSTALKER_LIGHTING_DBG=1) before / after. Stands carry their flame (`carrier` data: light on the axis above the bowl, no self shadow).
- A mesh op stamps EVERY sub column it covers as a solid column from the ground, also outside its cells: floating parts need `"air": true`, and nothing may
  reach over void / back-wall cells.
- One light object per physical object (the light never shades an object by itself): one op per vase / barrel / stand.
- Compare lit shots only with the same LANDSTALKER_LIGHTING_DBG setting; check zoomed before / after pictures for hard edges (user rule: hard edges = bugs).

- **The GPU model buffer is finer than a game pixel** (2026-11-10, user in 670: 'wieder die hellen gruenen Teppichzeilen direkt unter der Tischplatte'): a
  slab whose BOTTOM outer edge is rounded or moved off the pixel grid (front grown 1) covers HALF carpet rows below the drawn edge band, and those half rows
  are lit as the slab's side face = bright strips. Keep the bottom outer edges of furniture tops SHARP and the visible front faces on the drawn / cell
  boundary (as the old boxes); round only edges whose rounding stays inside the drawn object. A 0-missed projection check does not catch this
  (it counts pixel centres): look at the in-game zoom.

- **After placing a model, check for OLD automatic shapes beside it** (2026-11-21): a mesh op only drops automatic shapes whose CENTRE lies in its cells; the catalogue lathe of a drawn object often sits one cell FORWARD (486 stone blocks: the 37 high lathe stayed next to the new block) or off the twig's foot cell. Count with lktest/placeholders.py or list the survey shapes within 2 cells of the new op; cover them with the op's cells or a 'remove' op.

- **An outdoor surface model owns its WHOLE op rectangle** (2026-11-27, room 503): LK_GLROOM clean-up sets every raised collision cell in the rectangle that no model covers to the ground, so a big rectangle around an L-shaped model flattened the 176 walkway and the 128 ledge (hard glow edge, user marked it). Split such a model into pieces whose rectangles hold only the model's own (void / barrier) cells; the cut faces lie inside the solid.

- **No mesh / height-map seam inside ONE drawn wall plane** (2026-11-27, room 486, user: 'immer noch ein schwarzer Streifen'): where a rock mesh piece and a height-map column (a walkable / blocked cell) meet in the same wall plane, the mesh's unlit side face peeks through the seam (GPU model buffer finer than the field) = a dark 3 px vertical line beside the light; also a door cell left open as a full-cell niche is wider than the drawn arch (dark jamb). Make the whole plane one kind: there the door wall became height-map columns at the drawn top (ground replace), doors stay closed for the light (the drawn opening stays black), lintel pieces only where the wall plane is all mesh. Measure such stripes with a luminance profile across the wall (old / new), not by eye.

## 5. Tools and paths
- Blender (Flatpak) needs `--filesystem=home` for scripts / files outside the sandbox; an ortho camera at distance > 100 needs `clip_end` raised; point the
  camera with a TRACK_TO constraint.
- Montage of PNGs: `ffmpeg -i a.png -i b.png -filter_complex hstack=inputs=2 out.png` (remake/tools/proxy_overlay.read_png does not read Blender's PNGs).
- Generated models / previews: `~/.landstalker_remake/assets/<name>/` (in git only the finished game models: `tools/game_models.py`); our measured numbers + builders: `remake/lib/furniture.py`.
- Edge overlays must also draw SILHOUETTE edges (model next to background) on the model side; an overlay of only normal / depth changes inside the model hid the porch's right edge and the hall corner (user 2026-11-20).
- Blender meshes from game coordinates: y is flipped, so reverse the face order or booleans (EXACT solver) treat the cutters inside out (only slits cut); write the OBJ back with the order reversed again.

- **Keep every part of a light model inside its op cells, even by 1 unit** (2026-11-27, room 524 shrine): knobs reaching 2.5 past the porch cells and column rings 1.9 past theirs made vertical stripes every 16 units on the wall below (the light works in 4 unit sub columns; the neighbour cell's sub column became model-owned). Cure without changing the picture: move the part ALONG THE VIEW RAY (-1, -1, -1) until it is inside (pixel-identical in the game view); cap radii at the cell; the remake variant keeps the measured size.
- **Depth along the view ray decides 'on the wall' vs 'free-standing'** (2026-11-27, 524): the shrine's columns looked like half columns on the wall; the plinth foot on the porch floor (80) and the two single blocked collision cells put them 24 units in front of it, under a porch roof slab. Check the foot height and the collision before choosing.

- **Cliffs below walkways: the face follows the walkway edge, not the drawn bank** (user 2026-11-27, room 465 marks): a rock solid placed in front of a walkway to meet the drawn river bank made faces across the edge above. Lower the river level until no rock cell is needed (465: -32) and make the walkway cells along the cliff real blocks (the height field draws a bright 1 px seam at its +x / +y corners; a model does not). Check with a depth-buffered LIGHT VIEW (+x red, +y blue, up green over the drawing, back faces culled; the user reads the face directions from it) - the first painter-sorted overlay without depth misled both of us.
- **Check which faces look at the sun before building** (2026-11-30, room 465): compute N.L and the self shadow of the visible faces for the hours 8..17; a small face turned to the sun under an overhang is a dark patch. Transition zones between two profiles need a finer grid (2 units in z, 0.1..0.25 cells along the wall), else fine teeth appear in the preview.
- **At the water a LIGHT shape ends about 0.75 px behind the drawn edge** (user's idea 2026-11-30, room 489; full rule at the top of `landstalker/docs/LESSONS.md`): the shadow runs on under the drawn rim, no bright seam. Follow the drawn steps; a straight edge costs much more visible rock. The remake model keeps its own clean edge.
- **Light shapes: count and draw overlays at the pixel's upper left corner** (the light samples there, not at the centre; 2026-12-01, HANDOFF 0a581), and look at the face directions before a test build (flat boards beside round logs = thin light strips).

- **Thin hanging parts (sails, cloths) under / in another model's rectangle** (2026-12-04, ship 495 sail, ~15 test builds): (1) a front / back sheet pair exactly along the view ray fights in the GPU model buffer (jagged dark patch); give thickness ACROSS the cloth, e.g. back = front + (-6, -6, 0) (same U, the side edges edge-on). (2) The 4 unit field samples sub column CENTRES: a cloth must hold one centre in every column it crosses (>= 4 deep), and must not reach a further row only partly (floating part slabs: AO bands). (3) Separate plates leave cracks the light sees through (picket stripes): ONE closed piece. (4) **Every sub column belongs to the FIRST mesh op that stamps it**: a sail listed after the hull lived in hull-owned columns and half of it was AO-dark with a straight edge; list the thin part first. (5) Then the ground below it is the game's cell height at that moment: a collision barrier (240) under the sail = a false floor; op `ground` + `replace` with the drawn height. (6) Thin poles (mast, yard) as `g nofield`: in the field they darken what is in front of them by AO.

- **Check the full lift and landing with the hands fixed** (2026-12-18, Nigel). Moving an elbow to clear a long ear can open a gap at the shoulder. Aim the forearm about the wrist, adjust the sleeve to reach the shoulder and compare both hands with the original motion. Check the deformed ears against the sleeves, cuffs and arms at every frame. CarryJump briefly touched the left ear even when Carry and CarryWalk were clear.

- **Animated distance meshes (2026-12-20).** Measure geometry, morph buffers, animation and images separately. Nigel's morph data alone used about 11.6 MB. Simplify each material with its normals and pose deltas, then remap all attributes together. Keep the layered villager hems and sleeve bands intact up close. Pinning only their borders still let adjacent layers cut through. Reuse repeating fabric UVs for colour only. In Godot, keep constant tracks when importing animations so Stand resets the sword and legs after Slash and Walk. Test every return to Stand and switch detail during playback.

- **Measure the exported opening (2026-12-20).** A beam centred at 38.5 with a radius of 4 lowers a nominal 35-unit opening by half a unit. Trim only the span above the entrance. Check both exported meshes with horizontal rays. The visual roof seam can disagree with the automatic split between doors, as in the Massan east pair.
- **Compact materials (2026-12-20).** Opaque hand-painted wood and straw swatches tolerate JPEG quality 86. For A the seven close images went from 560,449 to 47,958 bytes. Keep the originals in the Blender source. Build near before far because the Godot viewer rejects a distant file older than its close mesh.

- **House proportions (Massan C, 2026-12-20).** A 57 degree turn foreshortens the long wall. For a measured comparison, use 45 degrees azimuth, 30 degrees elevation, orthographic width in reference pixels divided by sqrt(2), and a vertical scale factor of sqrt(2/3) only for the comparison render. Keep the GLB and normal camera views at natural height. Include adjacent houses for occlusion. The user wants the short ridge poles to come straight out of the reed surface without a raised collar.

- **Hanging signs (Massan G, 2026-12-21).** Centre the nail and frame on the midpoint of the two supporting timbers. Check the gaps head-on in the exported meshes. Mirror only the relief when changing the handle side.

- **Massan foliage and statue (2026-12-21).** A round shrub can close a row while still leaving a hole where four cells meet. Test the full square including corners in both exports. Rotate hedge instances by quarter turns. Keep the 16-unit walking plane independent of the leaf tips. Keep the exposed sides round. Split each diagonal between two directional joins whose weights add up to one. Convert neighbours into local space for rotated instances. All shapes share vertex order, UVs and leaf placement. Set the default shape weight explicitly to zero when exporting so the standalone model opens round. For the statue, pose the villager's arms before fusing the sculpt. Check the original standing height by graphic index in the sprite dimensions table. The entity type indexes a different table.

- **Modular fence (2026-12-21).** Stop each row half a stake spacing inside the boundary. With five stakes per 16 units this leaves 1.6 units from each boundary to the last centre. Keep both rail profiles identical even across detail levels and recess the closing faces. Check opposite ends after a quarter turn and include the doorpost stones when measuring the footprint.

- **Rock outcrop (2026-12-21).** The first light, smooth contours read as columns. Break the silhouette with sloping, offset planes and a few pinched rock seams. Preserve long flat faces and soften only their edges. Project the outline of each trailing leaf onto the final rock surface along with the stem, otherwise the tips disappear over the ledge. Check the result in both meshes.

- **Animal colours in Godot (2026-12-21).** The Blender preview showed the vertex colours and the village loader lost them. Put the tints and baked shading in the base colour image, leave padding around each patch for filtering and check the exported eyes, beak and nose in the actual scene. Test contact at game speed using distance travelled per cycle.
- **Arms and wrists must stay humanly possible** (2026-12-21, user on a draw pose: 'komplett verdreht ... Verdrehungen, die in der Realitaet nie funktionieren wuerden'). Reaching a point with IK says nothing about the joints: the first draw pulled the sword sideways away from the body while the chest was still turned the other way (wrist bent 76 to 100 degrees, 83 sideways). Measure elbow bend, forearm twist (0 = thumb up), wrist flex and sideways bend for EVERY pass (`arm_angles`, `LIMITS` in recipes/nigel/moves01.py). Search the free values (scabbard direction, chest turn, elbow place) for the cheapest pose and solve the elbow path over the whole clip (Viterbi). For the draw the left hand turns the scabbard across the belly, the right arm hardly moves.
- **A blade longer than the arm** cannot leave the scabbard in a straight pull. Slide it 8 of 14.6 units, the point leaves while turning (one or two passes, not visible in the game).
- **Test sequences:** look at ONE full picture before cutting sheets. Clear the view first (no villagers, open ground, camera at the figure's height).
- **Clothes parts start on a seam** (2026-12-21, Nigel's collar): a ring placed around the neck looked like a floating hood and showed the pack through the gap. Measure the opening of the shirt (ray cast against the skin of the neck) and start every column of the new part there. The simple shape won over folded collar leaves.
- **Joints of a computed pose** (2026-12-22, user: 'the elbow no longer joins the upper arm'): a bone's origin is not always its joint. Compare the POSITION tracks of the approved clips with the rest pose: if they move, solve the pivot from them (least squares over rotation / position pairs) and place the bone by it. Limiting the bend only hid the fault. Look at each joint from three sides at 2 m, whole-figure pictures do not show it.
- **Combo timing** (2026-12-21, user): the next press belongs to the END of a cut. Hold the pose there and open the window then; do not buffer early presses. (2026-12-22, his OK: 0.15 s of tolerance before the window, for the fight felt stiff; the window itself stays.)
- **Faces: check 90 degrees and from above** (2026-12-21, user on the bears' eyes). A stack of flat discs looks right from the front and floats from the side. Seat eyes, brows and lashes on the real skull surface (ray cast, `recipes/massan_eyes.py`), rims below the fur, and look at the reduced game mesh as well.
- **Small hands from a voxel remesh** (2026-12-22, Friday): fingers closer than about three voxels grow together to a webbed hand. Remesh skin with hands at 0.034 for fingers 0.13 apart.
- **A new shape key is only reset by clips that key it.** Godot leaves a morph at its last value when the next clip has no track for it (backpack flap stayed open). Ease such values back in code.
- **Cloth next to hair:** weight the free edge of a collar to the hair's bone, or the hair cuts through as soon as the body leans and the head stays level. Count the hair points outside the cloth over all clips.
- **A cheeky face** (2026-12-22, Friday): symmetric features on a ball read as a flat doll. What helped: eyeballs with lids as shells instead of painted discs, one lid lower and the other brow up, a mouth that is open and higher on one side, relief in sockets and cheeks. Do not narrow the jaw of a young face, the user saw a starved model at once.
- **Check a figure inside another one by numbers:** count her points outside the container for every pass (`below`, `back`, ray against the flap). Previews from one side hid three faults.
- **Show no broken in-between pictures.** Check the placement on one small picture first, before making a sheet.
- **Measure the opening before anybody looks out of it** (2026-12-22, user on Friday in the backpack: 'warum misst du dann die Oeffnung nicht?'). The seat was taken over from an older version whose 'edge' was the top of the side pocket. A height map of the bag without the flap (rays from above, piece by piece) showed at once that there was no opening at all, only closed cushions. Check three things in numbers and in one picture WITHOUT the figure: where is the rim, how wide is the hole, what lies below it. A test 'nothing sticks out' says nothing about coming out at the right place.
- **An opening must open once and close once** (2026-12-22, user: 'flackert'). Two closed solids that change places with a shape key look torn half-way: let the visible rim stand still and move only the filling behind it. Other clips key the same shape to 0, so an interrupted clip needs its own memory of the value in the game code.
- **Charm of a sprite = silhouette first** (2026-12-22, Nigel, people find the model less charming; PROPOSALS only, nothing changed). Same view and height, sprite against model: feet 0.53 of the height wide against 0.26 (Stand), full mitten-like gloves against small hands with bare fingers, run upright with the sole kicked forward against a sprinter's lean, dark pixels 31 .. 36 % (outline, black chest, shadow under the fringe) against 2 .. 8 %, one shiny gold family for hair / skin / boots, grey-white trousers. Sketches with scaled bones: lktest/nigel_charme/AKTUELL_nigel_vorschlaege.png.
- **Check painted colours in the exported file, not in Blender** (2026-12-22, charm01): the exporter wrote white for the whole body mesh without a word. Read COLOR_0 back and assert a known value. A dotted shadow close up is Godot's sun size (`light_angular_distance` > 0), not the model.
- **Dirty shadows under a chin: look at the light from below first** (2026-12-22, villagers). I painted folds, then brightened the muzzle, then suspected the cloth texture; the cause was the ambient light, which had the wrong colour below the horizon. Test a figure in the REAL sky of the scene (a stand with another sky showed another fault), unpainted first, then change one thing.
- **A way out played backwards is no way in** (2026-12-22, Friday): she would hang with her legs through the pack. Give the return its own clip, place feet and hands on measured points (IK) and count the triangles that cross the leather per pass. Check such a scene in the whole picture too, not only in the crop: the fault may sit next to it.
- **A figure that is fine alone can look pasted into the world (2026-12-22, slime).** Judge it in the scene, not on a plain preview. Check against its neighbours: painted texture or even surface, soft or hard rim, warm or neutral light, contact shadow at the foot, light it passes on to the ground.
- **A closed hand that reads as a hand** (2026-12-22, orc; the first one was a flat mitten): the fingers start on the BACK of the hand, half of their first joint is
  visible from outside, knuckles as bumps, back of the hand narrow at the wrist and broad at the knuckles, thumb over the grip onto the index finger. Each finger its own
  melted piece, so the creases stay. `hand()` in `recipes/orc.py` builds it for any grip.
- **Bands, straps and belts follow the limb** (2026-12-22, orc): one radius per direction by rays on the melted skin, lightly smoothed. The largest radius for the whole ring floats.
- **Weapon hard to read on a sprite: enlarge ALL frames before naming it** (2026-12-22, orc): I built a club, the blow frames show an axe (pale fan on one side of the handle, round weight on the other). The user knew it.
- **A skirt over walking legs** (2026-12-22, orc): front and back bones alone let the thigh out at the SIDE. Three bones per leg (front, side, back) that follow the thigh with a soft limit, thighs slimmer where the cloth always hides them, half a unit of air at rest. Count skin outside the cloth on every frame AND look from both front corners, my first count missed the holes the picture showed.
- **A weapon carried while walking** cuts the own leg if it points inwards as in the stance: turn the handle straight ahead for the walk and let the arm swing a little outwards (measured with a triangle overlap per frame).
- **Shape key clips in the glTF export** (2026-12-22, orc's trail): Blender showed the trail, Godot did not. For shape keys the exporter writes only the ACTIVE action, others only when they lie on the key's own NLA tracks (one muted track per clip, with its slot). Check every clip of the exported file for a 'weights' channel and read the values in Godot.
- **Heavy instead of light walking** (2026-12-22, user on the orc): slower cycle, foot longer on the ground, set down flat and fast, the hips DROP right after the landing and rise slowly, wide sway over the planted foot, chest and head late.
- **A beak drawn from the front says nothing about its length** (2026-12-23, Wally: eagle, parrot and cormorant were all wrong). Ask for the KIND of animal or a photo before the second try; the user's penguin photo settled it in two rounds. Measure length to height, the line of the back and where the lower half ends.
- **Broad shoulders in a drawing seen from above are not a muscular figure** (2026-12-23, Wally): count the limbs on the SPRITE too (arms 2 to 3 px = thin). When drawing and sprite disagree about the build, show the lean version first.
- **Cloth over shoulders:** one sheet from belt to belt, every point seated by a ray on the finished body, then smoothed; its ends are drawn behind the belt. Front and back sheets made apart left the shoulder bare (2026-12-23, Nole).
- **Pale dots on thin dark lines, only from afar, only in Godot** (2026-12-23, Ink's furrows): the unused fields of the painted colour table are white and come through in its small mip levels. `figurekit.fill_palette` gives them the mean colour (called by `figurekit.export`; the older figures still have white fields).
- **Weapon arm by search, now in the kit** (2026-12-23, Nole): `rigkit.Rig.reach` takes grip, direction of the shaft and of the blade per key pose and finds forearm turn, wrist and elbow inside the limits of joints.py, frame after frame from the last one. Key poses: the shaft lies ACROSS the forearm; along it the wrist is wrung whatever you do.
- **Let the machine look for a weapon in the body** (2026-12-23): `Rig.crossing` counts the frames in which spear or halberd cut the figure, part by part. Still pictures had shown none of the ten places it found.
- **Skin at an elbow that is bent at rest:** weight by the plane that halves the elbow, not by the way along the forearm (Ink's upper arm crumpled). An arm out of a round hole may turn about itself (`Rig.roll`).
- **Short cloth over the thighs takes exactly the weights of the skin below it** (Wally's trunks): nothing comes through, no extra bones.
- **Faces from one clay** (2026-12-23, user on the first townsfolk: 'gesichter bitte besser und nicht diese aufgesetzten roten 3d backen'): nose, cheek bones, lips and chin are melted into the skull, brows are shaped bands with a point (one a little higher), the iris touches both lids and is lighter below, one corner of the mouth is higher. Compare every new face with Kayla, the Duke and Pockets BEFORE it is shown.
- **Rays must start outside** (`Skin.front` starts at y = -40): the bird's head lies at y = -46, his eyes were set on the back of the skull and nobody saw an error. For figures away from the origin use `hit((x, -95, z), Y)`.
- **Many figures at once:** one kit per kind, one recipe line per person; `go` catches errors so that one failure does not cost the whole run. Rest pose always with hanging arms.
- **Closed rings need an overlap:** the ends of a tube have one-sided tangents, a ring built from 0 to 360 degrees shows a dark seam (`figurekit.ring` runs one step further on both sides).
- **Long skirts do not follow the knees:** short steps (`stride` .4 to .6 in NigelWalk) under a bell on a bone of its own; with thigh weights the woman seemed to sit.
- **Compare every figure with its sprite from the game's angle, enlarged and side by side, front and back** (2026-12-23, user corrected a dozen figures I had read from small sprites or from names): camera azimuth 45 / 225, elevation 30. `PIC=v` in peoplekit / monsterkit renders these views. Entity names mislead (madame_yard = the shopkeeper with the patch).
- **Grey next to a colour is mostly the light on it, not metal** (Zak's 'steel' knee caps were scales); a colour that shows only in the back view is mostly hair (the soldier's 'neckerchief'); two light diagonals on a cap = horns; an edge light on a neckline is no ring.
- **Curved blades: belly and edge look away from the face.** In the kit `finish(blade=(0, 1, 0))` turns the side AGAINST the knuckles forward, so 'towards the knuckles' was wrong twice. Measure it: `monsters_base.belly` (alias `blade_check`) prints how far the middle of the blade lies away from the face in Stand, Walk and Attack.
- **Thin painted parts must not cast contact shade:** the mouth line darkened the skin points under it, long triangles carried that up as two smears below the nose. `massan_animals.no_shade` = groups left out (peoplekit: Face, Lids).
- **One colour per surface:** between two colours the texture coordinate runs over the colours that lie between them in the table = dark lines (spinner's shells). Shade with `gain`, or put a ramp into one cell of the table (fire demon).
- **Hewn stone:** hull of points on a rounded box, dissolve flat, bevel, then inset every side: its inner points lie in the plane, smooth shading leaves it flat (`stone` in monsters.py golem).
- **No crocodile for a dragon:** short deep snout, high brow, closed mouth, crest and cheek sails swept back; a row of outside teeth makes the crocodile.
- **Importing a .glb for frame checks:** set the scene to 60 frames per second BEFORE the import, otherwise every frame number is wrong.
- **Mouth and eyes seated by a ray hit the nose first** (2026-12-23, worm): start the ray between nose and face (`hit((x, y just before the face, z), Y)`), else teeth hang on the tip of the nose.
- **`limb` / `line` with axis X along X collapses** (lips from side to side, a tail that bends aside): give axis Z, else there is a notch or a cut off tip.
- **In a loop over the sides set `sculpt.group` at its START**: the last group of the first side (Foot-1) took half the rib cage of the skeleton along.
- **A skull is no sphere and no sum of eggs** (user: 'realistische Schaedelform'): eggs leave a dent between forehead and back; one loft from front to back (`skull2`): steep forehead, narrow temples, highest and widest behind the middle.
- **Dark blotches lie IN the skin**: flat eggs on a round back look like buttons; `spot` in manual_monsters.py projects a small patch onto the surface. Painted lines for the spine look like cracks, let the muscles make the furrow.
- **A carried club or sword: arm hanging as in the rest pose, shaft about 60 degrees to the forearm** (forward and down). Elbow out + fist turned inwards = 'haelt er komisch'.
- **Soles flat** (`monsterkit.legs(flat=)`): balls for toes touch the ground in points and the figure seems to float; big feet also need `info['sole']` higher, else the toes dip into the ground when walking.
- **A searched arm in a loop** needs a run-up (`Moves.walk` warms up 14 frames): the search depends on its past, the loop jumped by half a unit.
- **A broad blade must show its flat side in the stance** (edge aside), seen edge on it is a wire.
- **A dark ragged mass on a head is not at once hair** (lizard man): enlarge drawing AND sprite of the HEAD alone, trace snout tip, eye, jaw line and nape first. I had read a mane and a long crocodile snout; it was a scaled hump and a short lizard snout. Scales = rounded shields with a slightly raised hind edge (`scale`), pointed dark ones look like broken glass.
- **Ask what a creature IS before its parts** (2026-12-23): the specter's claws, horns and mouth were all 'right' and it still looked like an insect instead of a ghost; the ghost got a dragon's snout. Write one sentence first ('a torn sheet with a hole for a face'), every part has to serve it.
- **A face that is only a dark hole**: the dark egg must fill the opening and lie IN FRONT of the skin behind it (compare both front points in numbers), else it is a ball in a ring or a stain.
- **Flattening an ellipsoid by planes** needs its own support sqrt(sum (r d)^2), the box value cuts dents into it (golem).
- **Cloth lined by a second row of points**: the lining must stay inside the outer wall at ITS height, on a flaring hem 3 up means 1.5 inwards.
- **Skin that spans head and jaw** gets both bones by height; the nearest bone of the neck tore it 13 times its length.
- **Zak from the sprite and Zak from the drawing are two different figures** (2026-12-23): light on muscles had been read as mail and scales, wound cloth as golden rings, an axe in the hand not seen at all. For a named figure without a drawing: first look for what he HOLDS in every frame, ask for the drawing, only then build.
- **Two colours on one melted skin** (`dye` in recipes/zak.py): the field of the skin colour in the painted table becomes a small map (across = green to ochre, up = light), every point gets its place on it by position and normal. Soft border as painted, no patches, no seams.
- **Eyes lie IN the skull:** centre of the ball along the NORMAL of the skin at that place (`h - n*r*.8`), not straight behind the point seen from the front; else a turned eye bulges out at the side (frog). Grim look = lid almost closed, sloping to the nose, brow in front of it.
- **Corner of the mouth down:** a line of teeth that rises to the ear smiles like a crocodile; let the last fifth of the lip line sink.
- **Wings that fold:** turn every bone by a frame (direction + flat side of the wing), not by the shortest rotation; the shortest one twists each finger differently and the skin crumples. Folded = still a fan of about 30 degrees, never parallel fingers (rags).
- **Loincloth takes the weights of the thigh below it** (`torn_cloth`), two layers with different tears; below the belt it must flare at once, else the hip looks through.
- **A part of a garment must GROW OUT of the garment** (2026-12-23, Nigel's collar: 'wirkt aufgesetzt, dran geklebt'). Same colour and a seam without a gap were not enough. What made it one shirt: the cloth of the chest itself bends up into the collar, the hem runs on without a break from the slit round the collar, and the finished edge of the old part below is gone.
- **Ask for the picture before the third try:** four collars were built from words; with the official drawing the next one had the right form at once.
- **A folded leg pushes the knee outwards** (2026-12-23): if only hip and ankle are given, the knee stands beside the hip up to twice as far as the ankle. Give the knee its own place and turn thigh and shin round ONE hinge axis; measure from the front AND from behind (knee beside the line hip - ankle, lean of the thigh), not only from the side.
- **Swap of two meshes unseen** (Friday's tail): lay the end of the moving one exactly on the resting one, built from the TIP backwards; the slack goes where nobody looks. Measure the picture difference in the pass of the swap.
- **A build chain must stop at the first Traceback:** a later step took the old file and everything looked finished; the game still showed the old collar.
- **Painted shadows only where a part is ALWAYS hidden** (2026-12-23, Nigel's shoulder balls): the dark folds are computed in the rest pose; a part that comes out when the arm moves shows its dark paint as a patch. Look at joints in motion, in Godot, after the thinning.
- **What makes a breast plate look like a bra** (2026-12-23, four rounds): a deep round scoop, colour running up in two points to the straps, a soft vaulted field set ON the plate, a band below it. What makes it armour: a high flat neck, the plate ITSELF is the coloured form, one narrow hard rim, a fine ridge down the middle.
- **Worn things are built on the wearer**, the shop shows the same thing enlarged; never the other way round (a shop piece pulled to his bounding box fits nowhere).
- **Small pixel pictures: find the middle line first.** Boss and dome of the item pictures were read as one of a pair until the line neck - keel was drawn through them.
- **Ornaments set on a surface:** render once with back faces hidden (`use_backface_culling` on all materials) before Godot does it: all fields of `panel` looked inwards and were simply missing there.
- **Folds in cloth** (2026-12-23, Nigel's sleeves): a sharp furrow with ONE full ridge beside it, slanting, starting at an edge and fading out; rings round the arm look like a tyre. A formula that ends abruptly makes a ledge: fade it at both ends. Too few points round (under about 200 at arm size) turn folds into blotches.
- **A weave picture that is not square** (1024 x 128) needs its density measured apart along u and v on the old mesh; one number for both gives stripes.
- **Turned-up parts cover a lining:** clamp every ring outside of all that lies below (ray towards the axis), else the dark lining shows at the lower edge.
- **Something hangs over an edge** (2026-12-23, Friday's tail): make the edge a fixed point of its way and lay the rest from there; turning the chain joint by joint about its root takes it through the wall. The bones must be shorter than the bend. Measure the height over the edge per pass and let the recipe stop.
- **Two figures that hold on to each other: look at them RUNNING too** (2026-12-23): every check of Friday in the pack was made with Nigel standing; while he ran she was one pass late and stuck out of the leather. In Godot a BoneAttachment3D is updated after the skeleton: compute the place from `get_bone_global_pose` and set it where the carrier gets his own place in the picture.
- **Through a small opening: no knees** (2026-12-24, Friday crawling out): a figure that climbs out with bent legs needs room beside and below the edge; in a hole as wide as she is every bend goes through the wall. Belly over the edge and stretched legs behind need one number (how steep), and the clearance to the edge can be calculated.
- **A tail or cape that trails behind a flying figure** has to be laid in the space where the figure really flies, with every turn the game adds, else it cuts through what she leaves.
- **Colours from a picture of fields: no foreign colour beside a field** (2026-12-24, white points on Friday). MSAA reads the picture at the middle of the pixel, which may lie far outside a thin triangle. Two guesses were wrong (shrunken versions of the picture, cracks in the hair); what found it: the figure alone in a small Godot script, one thing switched off per picture (light, picture, reflection, smoothing), then the view ray through one white point.
- **A bare limb is one skin, not two parts with a ball** (2026-12-24, Nigel's arm; user: 'einfach eine Gliedmasse, die durchgehend ausschaut'). A ball between two rigid pieces reads as the joint of a doll, even in the same colour. One tube with points that follow both bones. The point the arm really turns about is NOT the head of the bone: solve it from the clips (least squares over all frames). Thickness and middle: measure the opening of the cuff round that point and search the values over all clips against the old arm, instead of trying by eye.
- **New geometry after the painting** (2026-12-24): charm01.py computes soft shadows from all parts; a part changed before that shifts the shadows and the thinning of its neighbours. Change it afterwards and compare old and new game file part by part.
- **Nose and ear joins (2026-12-28)** Shape the nose in the face mesh. Split shared edges on both sides and interpolate every skin and expression attribute. Look for an old occlusion stripe in the skin atlas. Check the saved model from the front and side under the same light. For Lara, move the long hair behind the ear while leaving the front lock over its root.

- 2026-12-31 A thin whistle or badge can disappear edge-on in the menu. Rock its decorated side through a small angle and check both the icon and the enlarged view.

- 2026-12-31 For a satin bow, carry the strip around the turn and back under the knot. Give the lining its own surface and close both hems. Check the silhouette at icon size and let the menu tilt compensate for the elevated camera.

- 2027-01-01 (user, demon king) Hair and cloak that fly in a drawing fly because the figure MOVES there. The standing model lets them hang; the flying belongs into the clips.
- 2027-01-01 (user) A nose set on the face looks pasted. `melt_nose` in `recipes/drawn/kit.py` refines the skin there and draws it out to the old nose (soft minimum), then takes the shade painted round it away.
- 2027-01-01 In `lock` / `line` the argument `axis` is the direction of the WIDTH. With the normal of the head in it every strand stands on edge and the hair looks like noodles or dreadlocks; give the tangent.
- 2027-01-01 Strands of the back of the head must run as a great circle OVER the crown. Turning the azimuth step by step leads them round the sides and leaves a hole at the crown.
- 2027-01-01 Front locks of Kayla and the Duke take their colour from the points (COLOR_0); exported again from Blender they are white. `ramps` in the kit turns them into a small picture.
- 2027-01-01 (user) Threatening: head bowed, one heavy frown with the sockets in shadow, slits with tiny pupils, teeth bared on one side, deep folds from nose to mouth. A grin with open eyes reads as cheeky.
- 2027-01-01 Ask of every belt what it lies OVER (Zak's lower belt over the apron), and centre what hangs in front unless the figure is turned in the drawing.
- 2027-01-01 Show a sheet drawing | front | head | back early: the user corrected five figures while the others were still being built.
- 2027-01-01 A second outfit needs no clips of its own: build it on the standing model, give every point the weights of the nearest skin (only from the bones its group may use) and multiply by the inverse of its own skinning (`recipes/drawn/transfer.py`).
- 2027-01-01 (user: 'das Holzbein ist noch lose') A group without a side in its name (`Peg`) fell to the left shin. After every rig look at each part in Walk, not only in Stand.
- 2027-01-01 Feathers and thorns go as ONE piece: weights from the point where they sit, found per separate piece; a long piece that runs along the bones (the arm) must be told apart by its reach, not by its number of points (thinning changes that).
- 2027-01-01 Lying and landing poses: measure the lowest point of the skin per frame and lift the whole clip by it (`lift` in motion.py / beasts.py), not for figures that stand in something (the eel's mud came up with it).
