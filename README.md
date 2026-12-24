# Music Generator

A rule-based and probabilistic music composition system that creates short musical pieces by combining harmonic progression generation, rhythmic variation, melody construction, and bass accompaniment. The generated arrangement is exported as a MIDI file.

> **Project status:** MIDI generation is implemented. A rendered audio preview (WAV/MP3) will be added in a future update.

## Piano Roll Preview

The following image shows a piano-roll view of the musical arrangement in FL Studio.

![Piano Roll Preview](assets/piano-roll.png)

## Overview

The project follows a modular composition pipeline:

1. **Harmony generation** — a weighted stochastic context-free grammar (SCFG) generates a sequence of harmonic degrees, which are converted into chords for the selected key.
2. **Rhythm generation** — each measure receives a duration pattern. Later measures can retain, simplify, complicate, randomize, or reuse a previous pattern.
3. **Melody generation** — notes are assigned measure by measure using the chord roots, the selected scale, and a probability table of melodic intervals.
4. **Bass generation** — chord tones are placed in a lower register and held through each measure.
5. **MIDI export** — melody and bass are written to separate MIDI tracks.

```mermaid
flowchart TD
    A["Key, number of measures, tempo"] --> B["Stochastic grammar"]
    A --> C["Rhythm generator"]
    B --> D["Chord progression"]
    C --> E["Rhythm patterns"]
    D --> F["Melody and bass assignment"]
    E --> F
    F --> G["MIDI export"]
    G --> H["suggestion.mid"]
```

## Methodological Inspiration

The design is inspired by the compositional pipeline described by Salim Perchy and Gerardo M. Sarria in **“Musical Composition with Stochastic Context-Free Grammars.”**

The paper presents music composition as a sequence of refinement stages. It describes a stochastic context-free grammar for harmonic progressions, a probabilistic rhythm model based on accents, and a probabilistic note-selection model based on interval dissonance.

This project adopts the broader idea of separating composition into connected stages and uses a stochastic grammar for harmonic progression generation. Its current rhythm and note-generation implementations are lightweight project-specific approaches; they should not be interpreted as an exact reproduction of every model in the paper.

**Reference**

Salim Perchy and Gerardo M. Sarria M., “Musical Composition with Stochastic Context-Free Grammars,” *Proceedings of the 8th Mexican International Conference on Artificial Intelligence (MICAI 2009)*.

- [Paper record / document on HAL](https://inria.hal.science/hal-01257155/document)
- [Proceedings PDF](https://www.micai.org/2009/proceedings/complementary/cd/ws-cvpr/87/MusicPerchySarria-FinalCameraRead.pdf)

## How It Works

### 1. Harmonic Progression

The grammar is defined in text files under `grammar/`. Each production rule has a probability, allowing the generator to sample different valid harmonic structures instead of relying on one fixed chord sequence.

The `Grammar` class loads the rules and selects productions using weighted random choice. `progression.py` expands the start symbol into a sequence of harmonic degrees. `main.py` then maps those degrees to chords according to the selected tonic and mode.

The default grammar path in the current implementation is `grammar/grammar_major.txt`.

### 2. Rhythm Generation

`rhythmGenerator.py` creates rhythmic patterns from a set of allowed note durations:

- `0.5`
- `1.0`
- `1.5`
- `2.0`
- `4.0`

For each measure, the generator fills the requested duration using these values. The `next_rhythm()` function can preserve the previous pattern or choose one of four operations:

- **Simplify** — merge adjacent durations when their combined value is allowed.
- **Complicate** — split a duration into shorter values.
- **Randomize** — generate a new pattern.
- **Reuse** — select a compatible pattern from the rhythm history.

The current `compose.py` configuration uses four-beat measures (`measure_duration = 4.0`).

### 3. Melody Generation

`note_assigner.py` assigns MIDI pitches to the generated rhythm patterns. The first note of each measure is anchored to the current chord root. Subsequent notes are selected using the interval probability distribution stored in `intervals.txt`, while keeping the melody within the configured pitch range and scale.

The final melody note is moved to the root of the last chord to provide a sense of resolution.

### 4. Bass Generation

The bass part is built from the chord tones of each harmonic measure. The notes are placed in a lower register and sustained for the measure duration.

### 5. MIDI Export

`midi_export.py` uses **MIDIUtil** to write the generated parts into a two-track MIDI file:

- Track 1: melody
- Track 2: bass

The output file is named `suggestion.mid` by default.

## Project Structure

```text
Music-Generator/
├── grammar/
│   └── grammar_major.txt
├── compose.py
├── grammar.py
├── intervals.txt
├── main.py
├── midi_export.py
├── note_assigner.py
├── progression.py
├── rhythmGenerator.py
└── suggestion.mid
```

## Getting Started

### Requirements

- Python 3
- [MIDIUtil](https://pypi.org/project/MIDIUtil/)

The other modules used by the current generator are part of the Python standard library.

### Installation

Clone the repository and enter its directory:

```bash
git clone https://github.com/atabakabr/Music-Generator.git
cd Music-Generator
```

(Optional) Create and activate a virtual environment:

**Windows (PowerShell)**

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

**macOS / Linux**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install the MIDI dependency:

```bash
python -m pip install midiutil
```

### Generate a MIDI composition

Run the composition script from the repository root:

```bash
python compose.py
```

The script generates rhythmic patterns, creates a harmonic progression, assigns melody and bass parts, and exports:

```text
suggestion.mid
```

The generated MIDI file can be opened in a Digital Audio Workstation (DAW) such as FL Studio for playback, sound selection, editing, and rendering.

## Customization

The main generation settings are defined near the top of `compose.py`:

```python
key = "C Major"
num_measures = 4
measure_duration = 4.0
bpm = 110
```

- `key` selects the tonic and mode used for chord and note mapping.
- `num_measures` controls the number of measures.
- `measure_duration` sets the duration of each measure in beats.
- `bpm` sets the MIDI tempo.

The current rhythm generator uses duration values in half-beat increments. Keep the requested measure duration compatible with those values.

## Audio Preview

**Coming soon.**

The current project exports MIDI rather than directly rendering WAV or MP3 audio. A rendered audio file will be added here when the audio-export step is ready.

Planned location for the future audio file:

```text
assets/generated-track.mp3
```

After adding the file to the repository, this section can be updated with a direct link:

`[Listen to the generated composition](assets/generated-track.mp3)`

## Notes

- This is a rule-based and probabilistic composition project, not a trained neural-network music-generation model.
- The output is stochastic: repeated runs can produce different progressions and rhythmic patterns.
- The committed `suggestion.mid` is a MIDI artifact; actual playback sound depends on the instrument or sound library used by the DAW.

## License

No license is currently specified in this repository.
