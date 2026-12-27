#!/usr/bin/env python3
"""hdstop.py <disc .cue> <new pack folder> [arguments of gt2_hdpack.py]: makes the HD pack as the launcher does and stops it as its Cancel button does, when the AI has done 40 % of its pages; then makes it again.
HALF=1 ends after the stop, HALF=2 only makes it again: two jobs, so that others can use the computer in between.
Fails when no page was kept, when the second run did not use the kept ones, or when something of the unfinished work is left at the end."""
import glob, os, re, subprocess, sys, time
cue, out, more = sys.argv[1], sys.argv[2], sys.argv[3:]; tool = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'gt2_hdpack.py')
half = os.environ.get('HALF', '')
if half != '2' and os.path.exists(out): sys.exit(out + ' exists')
def run(stop):
    t = time.time(); p = subprocess.Popen([sys.executable, '-I', '-B', tool, cue, '--out', out, '--launcher', *more], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True); said = []; last = ''; of = 0
    for line in p.stdout:
        text = line.rstrip().partition(' ')[2] if line.startswith('@') else line.rstrip(); step = re.sub(r'[:,]? *\d+ of \d+$', '', text); m = re.fullmatch(r'Pass 2: AI: (\d+) of (\d+)', text)
        if step != last: print('%5.0f s  %s' % (time.time() - t, text), flush=True); last = step; said.append(text)
        if stop and m and int(m[1]) >= .4 * int(m[2]) and not of: of = int(m[2]); print('%5.0f s  -- stopped as Cancel does, at %s' % (time.time() - t, text), flush=True); p.stdin.close()
    c = p.wait(); print('%5.0f s  ended with code %d' % (time.time() - t, c), flush=True); return said, of
def kept(): return len(glob.glob(os.path.join(out, 'tools', 'unfinished', '*', '*.png')))
of = run(True)[1] if half != '2' else 'the'; n = kept(); print('kept: %d files of %s pages; in the folder: %s' % (n, of, sorted(os.listdir(out))))
if not of or not n: sys.exit('FAILED: nothing was stopped, or nothing was kept')
if os.path.exists(os.path.join(out, 'Hashes.ini')): sys.exit('FAILED: a pack that was stopped is installed')
if half == '1': print('STOPPED, and kept for later'); sys.exit()
time.sleep(3); said, _ = run(False); again = next((s for s in said if 'from the run before' in s), None)
if not again: sys.exit('FAILED: the second run began again')
if kept() or not os.path.exists(os.path.join(out, 'Hashes.ini')): sys.exit('FAILED: no pack, or unfinished work left')
print('STOP AND CONTINUE OK:', again)
