
from grammar import Grammar
from progression import generate_progression
import math


def parse_key(key_str):
    """'C Major' -> ('C', 'Major')"""
    parts = key_str.strip().split()

    if len(parts) != 2:
        raise ValueError("Key must be in the format 'C Major' or 'A Minor'")

    tonic = parts[0]
    mode = parts[1].capitalize()

    if mode not in ('Major', 'Minor'):
        raise ValueError("Mode must be Major or Minor")

    chromatic = {
        'C': 0, 'C#': 1, 'Db': 1,
        'D': 2, 'D#': 3, 'Eb': 3,
        'E': 4, 'F': 5, 'F#': 6,
        'Gb': 6, 'G': 7, 'G#': 8,
        'Ab': 8, 'A': 9, 'A#': 10,
        'Bb': 10, 'B': 11
    }

    if tonic not in chromatic:
        raise ValueError(f"Invalid tonic: {tonic}")

    return tonic, mode


def degree_to_chord(degree, tonic, mode='Major'):
    chromatic = [
        'C', 'C#', 'D', 'D#', 'E', 'F',
        'F#', 'G', 'G#', 'A', 'A#', 'B'
    ]

    tonic_map = {
        'C': 0, 'C#': 1, 'Db': 1,
        'D': 2, 'D#': 3, 'Eb': 3,
        'E': 4, 'F': 5, 'F#': 6,
        'Gb': 6, 'G': 7, 'G#': 8,
        'Ab': 8, 'A': 9, 'A#': 10,
        'Bb': 10, 'B': 11
    }

    major_intervals = [0, 2, 4, 5, 7, 9, 11]
    minor_intervals = [0, 2, 3, 5, 7, 8, 10]

    chord_types_major = ['', 'm', 'm', '', '', 'm', 'dim']
    chord_types_minor = ['m', 'dim', '', 'm', 'm', '', '']

    deg_map = {
        'I': 0, 'II': 1, 'III': 2, 'IV': 3,
        'V': 4, 'VI': 5, 'VII': 6,
        'i': 0, 'ii': 1, 'iii': 2, 'iv': 3,
        'v': 4, 'vi': 5, 'vii': 6
    }

    degree = degree.strip()

    suffix = ''
    base_degree = degree

    if degree.endswith('dim') or degree.endswith('dis'):
        base_degree = degree[:-3]
        suffix = 'dim'
    elif degree.endswith('M7'):
        base_degree = degree[:-2]
        suffix = 'M7'
    elif degree.endswith('m7'):
        base_degree = degree[:-2]
        suffix = 'm7'
    elif degree.endswith('7'):
        base_degree = degree[:-1]
        suffix = '7'

    if base_degree not in deg_map:
        raise ValueError(f"Invalid chord degree: {degree}")

    if tonic not in tonic_map:
        raise ValueError(f"Invalid tonic: {tonic}")

    if mode == 'Major':
        intervals = major_intervals
        types = chord_types_major
    elif mode == 'Minor':
        intervals = minor_intervals
        types = chord_types_minor
    else:
        raise ValueError(f"Invalid mode: {mode}")

    deg_idx = deg_map[base_degree]

    root = chromatic[
        (tonic_map[tonic] + intervals[deg_idx]) % 12
    ]

    chord_type = types[deg_idx]

    if base_degree.islower() and suffix == '':
        if chord_type == '':
            chord_type = 'm'

    if suffix == 'dim':
        return root + 'dim'

    if suffix == 'M7':
        return root + chord_type + 'M7'

    if suffix == 'm7':
        return root + 'm7'

    if suffix == '7':
        return root + chord_type + '7'

    return root + chord_type



def chord_to_notes(chord_name):
    chromatic = [
        'C', 'C#', 'D', 'D#', 'E', 'F',
        'F#', 'G', 'G#', 'A', 'A#', 'B'
    ]

    flat_to_sharp = {
        'Db': 'C#',
        'Eb': 'D#',
        'Gb': 'F#',
        'Ab': 'G#',
        'Bb': 'A#'
    }

    if len(chord_name) > 1 and chord_name[1] in ('#', 'b'):
        root = chord_name[:2]
        qual = chord_name[2:]
    else:
        root = chord_name[0]
        qual = chord_name[1:]

    root = flat_to_sharp.get(root, root)

    if root not in chromatic:
        raise ValueError(f"Invalid chord root: {root}")

    root_idx = chromatic.index(root)

    chord_intervals = {
        '': [0, 4, 7],
        'M': [0, 4, 7],
        'm': [0, 3, 7],
        'dim': [0, 3, 6],
        '7': [0, 4, 7, 10],
        'M7': [0, 4, 7, 11],
        'm7': [0, 3, 7, 10],
        'dim7': [0, 3, 6, 9]
    }

    if qual not in chord_intervals:
        raise ValueError(f"Unsupported chord quality: {qual}")

    intervals = chord_intervals[qual]

    notes = []

    for interval in intervals:
        note = chromatic[(root_idx + interval) % 12]
        notes.append(f"{note}4")

    return notes


def generate_melody_measure(chord_name, rhythm_pattern):
    notes = chord_to_notes(chord_name)

    melody = []

    for i, dur in enumerate(rhythm_pattern):
        melody.append(notes[i % len(notes)])

    return melody


def generate_harmony(
    key="C Major",
    measures=8,
    rhythm=None,
    grammar_file="grammar/grammar_major.txt"
):
    """
    input:
        key: Musical key
        measures: Number of measures
        rhythm: Rhythm patterns for each measure

    output:
        dict containing progression and melody
    """

    if not isinstance(measures, int) or measures <= 0:
        raise ValueError("Measures must be a positive integer")

    if rhythm is None:
        rhythm = [[1, 1, 1, 1] for _ in range(measures)]

    if len(rhythm) != measures:
        raise ValueError("Number of rhythm patterns must match measures")

    for pattern in rhythm:
        if not pattern:
            raise ValueError("Rhythm patterns cannot be empty")

        if any(
            not isinstance(dur, (int, float))
            or not math.isfinite(dur)
            or dur <= 0
            for dur in pattern
        ):
            raise ValueError("Rhythm durations must be positive finite numbers")

    tonic, mode = parse_key(key)

    g = Grammar()
    g.load(grammar_file)

    prog_raw = generate_progression(g, 'S', measures + 1)

    prog_degrees = [
        sym for sym in prog_raw if sym != 'ana'
    ]

    attempts = 0

    while len(prog_degrees) < measures and attempts < 10:
        extra = generate_progression(
            g, 'S', measures - len(prog_degrees)
        )

        extra_clean = [
            sym for sym in extra if sym != 'ana'
        ]

        if not extra_clean:
            break

        prog_degrees.extend(extra_clean)
        attempts += 1

    prog_degrees = prog_degrees[:measures]

    if len(prog_degrees) != measures:
        raise RuntimeError(
            "Grammar could not generate enough chord degrees"
        )

    progression = [
        degree_to_chord(deg, tonic, mode)
        for deg in prog_degrees
    ]

    melody = []

    for i in range(measures):
        chord = progression[i]
        measure_melody = generate_melody_measure(
            chord, rhythm[i]
        )
        melody.append(measure_melody)

    return {
        "progression": progression,
        "melody": melody
    }


if __name__ == "__main__":
    test_rhythm = [
        [1, 0.5, 0.5, 2],
        [1, 1, 1, 1],
        [0.5, 0.5, 1, 2],
        [2, 1, 1]
    ]

    res = generate_harmony(
        "C Major",
        4,
        test_rhythm
    )

#    print(res)
#    print(degree_to_chord('II', 'C', 'Major'))    # Dm
#    print(degree_to_chord('VII', 'C', 'Major'))   # Bdim

#    print(degree_to_chord('i', 'A', 'Minor'))     # Am
#    print(degree_to_chord('vii', 'A', 'Minor'))   # G

#    print(degree_to_chord('V7', 'C', 'Major'))    # G7

#    print(chord_to_notes('CM7'))                  # C E G B
#    print(chord_to_notes('Dm7'))                  # D F A C
#    print(chord_to_notes('G7'))                   # G B D F
#    print(chord_to_notes('Bdim'))                 # B D F
#    print(chord_to_notes('Bb'))                   # Bb D F

