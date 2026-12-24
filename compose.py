"""Demo: python compose.py"""

import math

from note_assigner import assign_melody, assign_bass
from midi_export import export_midi
from main import generate_harmony
from rhythmGenerator import rhythm_generator, next_rhythm


# ========== Configuration ==========

key = "C Major"
num_measures = 4
measure_duration = 4.0
bpm = 110


# ========== Rhythm Generation ==========

rhythms = []
rhythms_history = []

previous_rhythm = None

for i in range(num_measures):

    if previous_rhythm is None:
        current_rhythm = rhythm_generator(measure_duration)
    else:
        current_rhythm = next_rhythm(
            previous_rhythm,
            rhythms_history,
            measure_duration
        )

    # Make sure each measure has the correct duration.
    if not math.isclose(
        sum(current_rhythm),
        measure_duration,
        rel_tol=0.0,
        abs_tol=1e-9
    ):
        raise ValueError(f"Invalid rhythm generated for measure {i + 1}")

    current_rhythm = current_rhythm.copy()

    rhythms.append(current_rhythm)
    rhythms_history.append(current_rhythm.copy())

    previous_rhythm = current_rhythm.copy()


# ========== Harmony Generation ==========

chords = generate_harmony(
    key,
    num_measures,
    rhythms
)["progression"]


# ========== Melody and Bass Generation ==========

melody = assign_melody(chords, rhythms, key)
bass = assign_bass(chords)


# ========== MIDI Export ==========

export_midi(
    melody,
    bass,
    "suggestion.mid",
    bpm=bpm
)


# ========== Results ==========

print("Generated Rhythms:")

for i, rhythm in enumerate(rhythms):
    print(
        f"Measure {i + 1}: {rhythm} | Total: {sum(rhythm)}"
    )

print("\nGenerated Music:")

for chord, measure in zip(chords, melody):
    print(chord, measure)