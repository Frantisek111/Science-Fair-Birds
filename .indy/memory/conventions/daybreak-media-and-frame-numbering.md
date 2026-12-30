---
kind: convention
status: active
paths: [film/timing.py, film/build.py, film/prototype.py, film/playback.py, film/remotion/Daybreak.tsx, film/robin.py, hidden_hours/edit.py, hidden_hours/assemble.py, hidden_hours/build.py, hidden_hours/score.py, hidden_hours/v11/contract.py, hidden_hours/v11/stage.py, hidden_hours/v11/angles.py, hidden_hours/v11/wing_audio.py, hidden_hours/v11/screening.py]
author: Codex Charlie
task: 327
updated: 2026-12-30T20:54:57.438Z
---

# Daybreak media and frame numbering

Version film sources and clean original CGI proofs only. Keep personal recordings, words, mixes, movies, Blender projects, the supplied robin, its maps and all robin proofs private on the owner’s Windows PC. Daybreak study stems are impact, matchcut, ink, capture and robin. A separately framed portrait adds -portrait. A–C use the first private camera folder. D uses the corrected CaptureV3 cameras. Match each mix by exact stem. Daybreak uses 30 fps. film/timing.py and Remotion count from zero, Blender from one. Offset 56 marks contact in A–C and the in-flight lens glint in Capture and Robin. Their feet land at 84. Use timing.landing(study), timing.markers(study) and timing.edit(study).

The Hidden Hours is a separate 24 fps film. The owner’s 30 December overhaul calls for a genuine great tit (Parus major). Preserve the earlier robin-based V8 and V10 as prototypes. V11 needs six photographic stills, a 6–10 second proof and owner review before final rendering. V11 uses zero-based absolute MapV2 pictures for Blender frames and six-digit PNG names alike. First contact is Blender frame 682 and PNG 000682, second pad contacts at 684. Study ranges are inclusive. Legacy V8/V10 camera files instead use one-based local Blender frames. edit.py defines 2,000 sample frames per picture at 48 kHz. The current 120-second MapV2 uses the owner's 30 supplied lines and starts at recorded sample 800. The private word file already uses edit time.

For legacy V8/V10 only, first grip is shot 05 local offset 73, frame 74, global PNG 000682 and full Blender edit frame 683. In the 287-picture MapV1 landing prototype it is edit frame 215. Both correspond to source sample 1,364,800. Do not mix the two clocks or apply an audio offset twice. A stronger landing uses --impact-db with the ordinary score gain. Only the two pad contacts and rail change, within movie samples [1364000,1375920) for this cut.

For the V11 landing study, angles.py selects cuts with exclusive stops within the inclusive 480–719 proof. Views switch on 538, 609, 668 and 693. The screening editor numbers its 240 frames from one. Subtract 479 from an absolute V11 picture to get the screening frame. The first and second touches are 203 and 205 there. Vocal page ages never reset on a camera change. The 609 cut interrupts the original 601–620 page. Calibrated GreatTit01 uses the identical song and impact from Plus06, with the original foley retimed for the actual wrist motion.
