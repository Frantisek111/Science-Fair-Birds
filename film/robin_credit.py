"""Model attribution for the supplied bird, separate from the music and film."""

import bpy


CREDIT = (
    "Bird model — Eurasian Robin (Free download) by Nestaeric\n"
    "https://sketchfab.com/3d-models/eurasian-robin-free-download-1fe1c2ba2c854eaca7703cce3c296b57\n"
    "The matching model on Sketchfab is licensed under CC BY 4.0.\n"
    "https://creativecommons.org/licenses/by/4.0/\n"
    "Daybreak uses the supplied rig with retimed flight and landing, "
    "new Cycles materials and a curved approach to the bamboo perch.\n"
    "This credit and licence apply to the model alone."
)


def attach():
    """Keep earlier notes intact when preparing a listening copy."""
    for note in bpy.data.texts:
        if note.as_string().strip() == CREDIT:
            note.use_fake_user = True
            return note.name
    note = bpy.data.texts.new("Daybreak | Robin attribution")
    note.write(CREDIT)
    note.use_fake_user = True
    return note.name
