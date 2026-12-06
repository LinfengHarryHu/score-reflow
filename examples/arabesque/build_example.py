"""Reproduce the authorized source-based layout; requires LilyPond 2.26.0.

python build_example.py --lilypond-bin /path/to/lilypond-2.26.0/bin
Only formatting, a skip-only break voice, and link syntax are changed.
"""
import argparse
import difflib
import hashlib
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent


def fingerprint(path):
    st = path.stat()
    return {'sha256': hashlib.sha256(path.read_bytes()).hexdigest(),
            'size': st.st_size, 'mtime_ns': st.st_mtime_ns}


def music_block(text):
    return text[text.index('Global ='):text.index('\\score')]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--lilypond-bin', required=True, type=Path)
    args = parser.parse_args()
    binary = args.lilypond_bin
    exe = binary / ('lilypond.exe' if (binary/'lilypond.exe').exists() else 'lilypond')
    python = binary/'python.exe'
    python = python if python.exists() else Path(sys.executable)
    version = subprocess.check_output([str(exe), '--version']).decode('utf-8')
    if '2.26.0' not in version:
        raise RuntimeError('This reviewed example pins LilyPond 2.26.0')
    before = {n: fingerprint(ROOT/n) for n in ['original.pdf','original.ly']}
    source = (ROOT/'original.ly').read_text(encoding='utf-8')
    converted = subprocess.run([str(python), str(binary/'convert-ly.py'),
                                str(ROOT/'original.ly')], capture_output=True, check=True)
    compatible = converted.stdout.decode('utf-8')
    (ROOT/'conversion.log').write_bytes(converted.stderr)
    (ROOT/'compatible.ly').write_text(compatible, encoding='utf-8')
    paper = r'''
\paper {
  #(set-paper-size "letter")
  left-margin = 12\mm
  right-margin = 12\mm
  top-margin = 14\mm
  bottom-margin = 14\mm
  print-page-number = ##t
  print-first-page-number = ##t
  ragged-bottom = ##t
  ragged-last-bottom = ##t
  system-system-spacing.basic-distance = #16
  system-system-spacing.minimum-distance = #12
  system-system-spacing.padding = #4
}
'''
    practice = compatible.replace('#(set-global-staff-size 16)',
                                  '#(set-global-staff-size 21.34)')
    practice = practice.replace('\\include "nederlands.ly"',
                                '\\include "nederlands.ly"\n'+paper)
    practice = practice.replace('tagline = \\markup {',
                                'tagline = \\markup \\abs-fontsize #8 {')
    breaks = []
    for bar in range(1,34):
        command = '\\noBreak'
        if bar % 12 == 0:
            command = '\\pageBreak'
        elif bar % 3 == 0:
            command = '\\break'
        if bar == 33:
            command = ''
        breaks.append(f'  s2 {command} % printed bar {bar}')
    voice = '\n  \\new NullVoice {\n'+'\n'.join(breaks)+'\n  }\n'
    practice = practice.replace('\\context Staff = "up" <<',
                                '\\context Staff = "up" <<'+voice)
    assert music_block(source) == music_block(compatible) == music_block(practice)
    (ROOT/'practice.ly').write_text(practice, encoding='utf-8')
    for name, a, b in [('compatibility.diff',source,compatible),
                       ('layout-only.diff',compatible,practice)]:
        (ROOT/name).write_text(''.join(difflib.unified_diff(
            a.splitlines(True), b.splitlines(True), fromfile='before', tofile='after')),
            encoding='utf-8')
    for folder, stem, input_file in [('baseline','baseline','compatible.ly'),
                                     ('reflow','arabesque-3bars','practice.ly')]:
        (ROOT/folder).mkdir(exist_ok=True)
        proc = subprocess.run([str(exe),'-o',str(ROOT/folder/stem),
                               str(ROOT/input_file)],capture_output=True)
        (ROOT/folder/'build.log').write_bytes(proc.stdout+proc.stderr)
        if proc.returncode:
            raise RuntimeError(f'Compilation failed: {folder}/build.log')
    midi = (ROOT/'baseline/baseline.mid').read_bytes()
    assert midi == (ROOT/'reflow/arabesque-3bars.mid').read_bytes()
    assert before == {n:fingerprint(ROOT/n) for n in before}
    result = {'lilypond_version':'2.26.0', 'source_files_unchanged':True,
              'source_fingerprints':before, 'music_definitions_identical':True,
              'music_definition_sha256':hashlib.sha256(music_block(source).encode()).hexdigest(),
              'baseline_and_practice_midi_byte_identical':True,
              'midi_sha256':hashlib.sha256(midi).hexdigest(),
              'printed_bars':33, 'bars_per_system':3,
              'systems_per_page':[4,4,3], 'source_based_reengraving_authorized':True}
    (ROOT/'source-validation.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    print(json.dumps(result,indent=2))


if __name__ == '__main__':
    main()
