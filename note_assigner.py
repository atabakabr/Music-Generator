"""Notes Assigner (section 4.3). Notes are MIDI numbers (C4 = 60).
A rhythm is a list of durations per measure, 1.0 = quarter note."""
import random
from pathlib import Path

PITCH = {'C':0,'C#':1,'Db':1,'D':2,'D#':3,'Eb':3,'E':4,'F':5,'F#':6,'Gb':6,
         'G':7,'G#':8,'Ab':8,'A':9,'A#':10,'Bb':10,'B':11}
SCALES = {'major':[0,2,4,5,7,9,11], 'minor':[0,2,3,5,7,8,10]}
CHORDS = {'':[0,4,7], 'm':[0,3,7], 'dim':[0,3,6], '7':[0,4,7,10], 'm7':[0,3,7,10]}
LOW, HIGH = 60, 86   # melody range: C4..D6, wide enough for an octave leap


def load_intervals(path=Path(__file__).with_name('intervals.txt')):
    table = {}
    with open(path, encoding='utf-8') as f:
        for line in f:
            line = line.split('#')[0].strip()
            if line:
                interval, prob = line.split()
                table[int(interval)] = float(prob)
    return table


def parse_chord(name):
    """'F#m' -> (6, [0, 3, 7])"""
    size = 2 if name[1:2] in ('#', 'b') else 1
    return PITCH[name[:size]], CHORDS[name[size:]]


def scale_notes(key):
    """All MIDI notes of a key such as 'G Major' or 'Bb Minor'."""
    tonic, mode = key.split()
    pcs = {(PITCH[tonic] + i) % 12 for i in SCALES[mode.lower()]}
    return [n for n in range(36, 109) if n % 12 in pcs]


def nearest_root(root, previous):
    options = [n for n in range(LOW, HIGH + 1) if n % 12 == root]
    return min(options, key=lambda n: abs(n - previous))


def next_note(current, scale, table):
    interval = random.choices(list(table), weights=list(table.values()))[0]
    steps = (interval - 1) * random.choice([1, -1])   # 1st = same note
    i = min(range(len(scale)), key=lambda k: abs(scale[k] - current))
    if not LOW <= scale[i + steps] <= HIGH:           # out of range: turn around
        steps = -steps
    return scale[i + steps]


def assign_melody(chords, rhythms, key):
    """Returns one list of (note, duration) per measure."""
    table, scale = load_intervals(), scale_notes(key)
    melody, previous = [], 67
    for chord, rhythm in zip(chords, rhythms):
        root, _ = parse_chord(chord)
        measure = []
        for k, duration in enumerate(rhythm):
            previous = nearest_root(root, previous) if k == 0 else next_note(previous, scale, table)
            measure.append((previous, duration))
        melody.append(measure)
    # the piece rests on the root of the last chord
    if melody:
        root, _ = parse_chord(chords[len(melody) - 1])
        note, duration = melody[-1][-1]
        melody[-1][-1] = (nearest_root(root, note), duration)
    return melody


def assign_bass(chords, beats=4):
    """One held chord per measure, in a lower octave."""
    bass = []
    for chord in chords:
        root, intervals = parse_chord(chord)
        bass.append(([48 + root + i for i in intervals], beats))
    return bass
