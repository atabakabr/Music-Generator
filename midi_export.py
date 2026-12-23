"""Writes melody and bass to a MIDI file.  pip install midiutil"""
from midiutil import MIDIFile


def export_midi(melody, bass, path='suggestion.mid', bpm=110):
    midi = MIDIFile(2)                      # track 0: melody, track 1: bass
    midi.addTempo(0, 0, bpm)

    time = 0
    for measure in melody:
        for note, duration in measure:
            midi.addNote(0, 0, note, time, duration, 90)
            time += duration

    time = 0
    for notes, duration in bass:
        for note in notes:
            midi.addNote(1, 1, note, time, duration, 65)
        time += duration

    with open(path, 'wb') as f:
        midi.writeFile(f)
