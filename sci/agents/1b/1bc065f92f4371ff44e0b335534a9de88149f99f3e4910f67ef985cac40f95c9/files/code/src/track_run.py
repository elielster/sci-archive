"""Run a track solver under a memory watchdog and record wall time and peak RSS (same harness for every track).

python3 -I src/track_run.py <limit_MiB> <result.json> <cmd> [args...]

Polls VmRSS of the child (and its children) every 0.1 s; kills the child when the limit is passed (exit status 'killed_rss').
Use it first on a 500-page sample, then on the full pile. The limit of the common brief is 400 MiB.
"""
import sys, subprocess, time, json, os, signal

limit = float(sys.argv[1]); out = sys.argv[2]; cmd = sys.argv[3:]


def rss(pid):
    tot = 0.0
    try:
        for l in open('/proc/%d/status' % pid):
            if l.startswith('VmRSS:'):
                tot += int(l.split()[1]) / 1024
        for t in os.listdir('/proc/%d/task' % pid):
            try:
                for c in open('/proc/%d/task/%s/children' % (pid, t)).read().split():
                    tot += rss(int(c))
            except OSError:
                pass
    except OSError:
        pass
    return tot


t0 = time.time()
p = subprocess.Popen(cmd)
peak = 0.0; status = None
while p.poll() is None:
    r = rss(p.pid)
    peak = max(peak, r)
    if r > limit:
        p.send_signal(signal.SIGKILL)
        p.wait()
        status = 'killed_rss'
        break
    time.sleep(0.1)
res = dict(cmd=cmd, limit_MiB=limit, peak_rss_MiB=round(peak, 1), wall_s=round(time.time() - t0, 2),
           status=status or ('ok' if p.returncode == 0 else 'exit_%s' % p.returncode))
json.dump(res, open(out, 'w'), indent=1)
print(json.dumps(res))
