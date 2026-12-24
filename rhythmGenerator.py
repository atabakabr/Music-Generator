import random
import math
from numbers import Real


ALLOWED_TIME_LAPS = [0.5, 1.0, 1.5, 2.0, 4.0]

ALLOWED_UNITS = [1, 2, 3, 4, 8]


def _time_to_units(Time):
    if isinstance(Time, bool) or not isinstance(Time, Real):
        raise TypeError("Time must be a number.")

    Time = float(Time)

    if not math.isfinite(Time) or Time <= 0:
        raise ValueError("Time must be a positive finite number.")

    units = round(Time * 2)

    if not math.isclose(Time * 2, units, rel_tol=0.0, abs_tol=1e-9):
        raise ValueError("Time must be a multiple of 0.5.")

    return int(units)


def _normalize_rhythm(rhythm):
    if isinstance(rhythm, (str, bytes)):
        raise TypeError("Rhythm must be a sequence of durations.")

    try:
        rhythm = list(rhythm)
    except TypeError:
        raise TypeError("Rhythm must be a sequence of durations.")

    normalized = []

    for duration in rhythm:
        if isinstance(duration, bool) or not isinstance(duration, Real):
            raise TypeError("Every rhythm duration must be a number.")

        duration = float(duration)

        if not math.isfinite(duration):
            raise ValueError("Rhythm durations must be finite.")

        units = round(duration * 2)

        if not math.isclose(duration * 2, units, rel_tol=0.0, abs_tol=1e-9):
            raise ValueError("Rhythm durations must be multiples of 0.5.")

        if units not in ALLOWED_UNITS:
            raise ValueError(f"Invalid rhythm duration: {duration}")

        normalized.append(units / 2)

    return normalized


def rhythm_generator(Time):
    remaining = _time_to_units(Time)

    GeneratedPattern = []

    while remaining > 0:
        candidates = [
            duration for duration in ALLOWED_UNITS
            if duration <= remaining
        ]

        randomTime = random.choice(candidates)

        GeneratedPattern.append(randomTime / 2)
        remaining -= randomTime

    return GeneratedPattern


def next_rhythm(PreviousRhythm, rhythmsHistory, Time):
    target_units = _time_to_units(Time)

    try:
        PreviousRhythm = _normalize_rhythm(PreviousRhythm)

        previous_units = sum(
            round(duration * 2) for duration in PreviousRhythm
        )

        if previous_units != target_units:
            PreviousRhythm = rhythm_generator(Time)

    except (TypeError, ValueError):
        PreviousRhythm = rhythm_generator(Time)

    if random.random() < 0.3:
        return PreviousRhythm.copy()

    action = random.choice([
        "simplify",
        "complicate",
        "randomize",
        "reuse"
    ])

    if action == "simplify":
        NextRhythm = rhythm_simplification(PreviousRhythm)

    elif action == "complicate":
        NextRhythm = rhythm_complication(PreviousRhythm)

    elif action == "randomize":
        NextRhythm = rhythm_generator(Time)

    else:
        valid_history = []

        if rhythmsHistory is not None:
            for rhythm in rhythmsHistory:
                try:
                    rhythm = _normalize_rhythm(rhythm)

                    rhythm_units = sum(
                        round(duration * 2) for duration in rhythm
                    )

                    if rhythm_units == target_units:
                        valid_history.append(rhythm)

                except (TypeError, ValueError):
                    continue

        if len(valid_history) > 0:
            NextRhythm = random.choice(valid_history).copy()
        else:
            NextRhythm = rhythm_generator(Time)

    return NextRhythm


def rhythm_simplification(PreviousRhythm):
    PreviousRhythm = _normalize_rhythm(PreviousRhythm)

    rhythm_units = [
        round(duration * 2) for duration in PreviousRhythm
    ]

    for i in range(len(rhythm_units) - 1):
        combined_units = rhythm_units[i] + rhythm_units[i + 1]

        if combined_units in ALLOWED_UNITS:
            new_rhythm = (
                rhythm_units[:i]
                + [combined_units]
                + rhythm_units[i + 2:]
            )

            return [duration / 2 for duration in new_rhythm]

    return PreviousRhythm.copy()


def rhythm_complication(PreviousRhythm):
    PreviousRhythm = _normalize_rhythm(PreviousRhythm)

    # Duration in half-beat units -> replacement durations.
    Complication_Rules = {
        8: [4, 4],  # 4.0 -> 2.0 + 2.0
        4: [2, 2],  # 2.0 -> 1.0 + 1.0
        3: [2, 1],  # 1.5 -> 1.0 + 0.5
        2: [1, 1]   # 1.0 -> 0.5 + 0.5
    }

    rhythm_units = [
        round(duration * 2) for duration in PreviousRhythm
    ]

    allowed_indices = [
        i for i, duration in enumerate(rhythm_units)
        if duration in Complication_Rules
    ]

    if len(allowed_indices) == 0:
        return PreviousRhythm.copy()

    target_index = random.choice(allowed_indices)

    split_notes = Complication_Rules[rhythm_units[target_index]]

    new_rhythm = (
        rhythm_units[:target_index]
        + split_notes
        + rhythm_units[target_index + 1:]
    )

    return [duration / 2 for duration in new_rhythm]
