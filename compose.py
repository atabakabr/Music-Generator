"""Demo:  python compose.py"""
from note_assigner import assign_melody, assign_bass
from midi_export import export_midi
from main import generate_harmony

key = "C Major"
rhythms = [[1, 0.5, 0.5, 2],            # later: output of the rhythm generator
           [1, 1, 1, 1],
           [0.5, 0.5, 1, 2],
           [2, 2]]
chords = generate_harmony(key, len(rhythms), rhythms)["progression"]

melody = assign_melody(chords, rhythms, key)
export_midi(melody, assign_bass(chords), 'suggestion.mid', bpm=110)

for chord, measure in zip(chords, melody):
    print(chord, measure)
