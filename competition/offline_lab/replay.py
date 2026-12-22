"""Read-only ROCK 4D replay. No ROS, device, model or network access."""
import argparse
import csv
import hashlib
import json
import math
import sys
import zipfile
from pathlib import Path
from statistics import mean, pstdev
from collections import Counter

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
APP = ROOT / "benchmarks/starry/rock-4d-ros2-follow"
sys.dont_write_bytecode = True
sys.path.insert(0, str(APP))
from rock4d_follow.policy import Detection, velocity, remaining_ns

ARCHIVE = HERE / "data/run-logs.zip"
KNOWN = "9d348d8325b02a448a274a0ac114754db9d6a8285be926b98cc2f964d8200d5a"
LEASE = 400_000_000
ZERO = (0., 0.)


class Candidate:
    """Offline hypothesis. Stops bypass all filtering."""

    def __init__(self, ema=True, slow=True, hold=True):
        self.ema, self.slow, self.hold = ema, slow, hold
        self.near = False
        self.previous = None
        self.last_stamp = 0
        self.deadline = 0
        self.output = (*ZERO, "idle")

    def stop(self, reason):
        self.previous = None
        self.deadline = 0
        self.output = (*ZERO, reason)
        return self.output

    def tick(self, now):
        if self.deadline and now >= self.deadline:
            return self.stop("camera_timeout")
        return self.output

    def step(self, payload, now):
        self.tick(now)
        try:
            d = Detection.parse(payload)
        except (ValueError, TypeError, KeyError, OverflowError):
            return self.stop("invalid")
        if d.captured_ns <= self.last_stamp or not remaining_ns(d.captured_ns, LEASE, now):
            return self.stop("bad_time")
        self.last_stamp = d.captured_ns
        t = d.target
        v, w, reason = velocity(t)
        if reason == "too_close":
            self.near = True
        if reason != "tracking":
            return self.stop(reason)
        if self.hold and self.near and t.width > .25:
            return self.stop("hold_near")
        self.near = False
        # Preserve the original dead zone and pivot. Never smooth through a reversal.
        if self.ema and self.previous is not None and self.previous * w > 0:
            w = .65 * w + .35 * self.previous
        self.previous = w
        if self.slow:
            v *= min(1., (.28 - t.width) / .13)
        self.deadline = d.captured_ns + LEASE
        self.output = (v, w, reason)
        return self.output


def events(z, name):
    for line in z.read(name + ".jsonl").splitlines():
        if line.lstrip().startswith(b"{"):
            yield json.loads(line)


def index(entries, event, key):
    result = {}
    for item in entries:
        if item["event"] == event and item.get(key) is not None:
            k = item[key]
            if k in result:
                raise ValueError(f"duplicate {event} {key}={k}")
            result[k] = item
    return result


def replay(path):
    with zipfile.ZipFile(path) as z:
        detections = index(events(z, "vision"), "detection", "captured_ns")
        control = list(events(z, "control"))
    commands = index(control, "command", "captured_ns")
    acks = index(control, "base_uart", "command_ns")
    trial = Candidate()
    ema = Candidate(slow=False, hold=False)
    slow = Candidate(ema=False, hold=False)
    limit = json.loads((APP/"chassis.rock4d-training.json").read_text("utf8"))["max_percent"]
    rows = []
    first = next(iter(detections))
    for stamp, raw in detections.items():
        if rows and stamp <= rows[-1]["stamp_ns"]:
            raise ValueError("non-monotonic input")
        payload = json.dumps(raw)
        target = Detection.parse(payload).target
        v, w, reason = velocity(target)
        cmd = commands.get(stamp)
        ack = acks.get(cmd["command_ns"]) if cmd else None
        # Log timestamps approximate arrival. No invented feedback for missing frames.
        now = cmd["command_ns"] if cmd else raw["time_ns"]
        nv, nw, mode = trial.step(payload, now)
        ev, ew, es = ema.step(payload, now)
        sv, sw, ss = slow.step(payload, now)
        match = None if not cmd else (cmd["reason"] == reason and
                math.isclose(cmd["linear_x"], v, abs_tol=1e-8) and
                math.isclose(cmd["angular_z"], w, abs_tol=1e-8))
        if ack and not stamp <= now <= ack["applied_ns"]:
            raise ValueError(f"invalid timing at {stamp}")
        rows.append(dict(stamp_ns=stamp, sec=round((stamp-first)/1e9, 6),
                         width=target.width if target else None,
                         confidence=target.confidence if target else None,
                         center=target.center_x if target else None,
                         cmd_ns=cmd["command_ns"] if cmd else None,
                         ack_ns=ack["applied_ns"] if ack else None,
                         right=ack["motor_percent"][0] if ack else None,
                         left=ack["motor_percent"][1] if ack else None,
                         at_limit=max(map(abs,ack["motor_percent"])) >= limit if ack else None,
                         ema_v=ev, ema_w=ew, ema_state=es,
                         slow_v=sv, slow_w=sw, slow_state=ss,
                         base_v=v, base_w=w, base_state=reason,
                         trial_v=nv, trial_w=nw, trial_state=mode, match=match,
                         to_cmd_ms=(now-stamp)/1e6 if cmd else None,
                         to_ack_ms=(ack["applied_ns"]-now)/1e6 if ack else None,
                         total_ms=(ack["applied_ns"]-stamp)/1e6 if ack else None))
    return rows


def metrics(rows, prefix):
    v = [x[prefix+"_v"] for x in rows]
    w = [x[prefix+"_w"] for x in rows]
    moving = [bool(a or b) for a, b in zip(v, w)]
    return dict(moving=sum(moving), stops=sum(a and not b for a,b in zip(moving,moving[1:])),
                linear_tv=round(sum(abs(a-b) for a,b in zip(v,v[1:])), 4),
                angular_tv=round(sum(abs(a-b) for a,b in zip(w,w[1:])), 4),
                mean_v=round(mean(v), 5))


def distribution(values):
    data = sorted(x for x in values if x is not None)
    if not data:
        raise ValueError("no matched data")
    return dict(mean=round(mean(data),3), sd=round(pstdev(data),3)) | {key: round(data[math.ceil(p*len(data))-1], 3)
            for key,p in [("p50",.5),("p95",.95),("p99",.99),("max",1)]}


def analyze(path):
    sha = hashlib.sha256(path.read_bytes()).hexdigest()
    if path.resolve() == ARCHIVE.resolve() and sha != KNOWN:
        raise ValueError("original archive checksum mismatch")
    rows = replay(path)
    stats = dict(sha256=sha, frames=len(rows), duration=rows[-1]["sec"],
                 matched=sum(x["total_ms"] is not None for x in rows),
                 missing=[x["stamp_ns"] for x in rows if x["total_ms"] is None],
                 checked=sum(x["match"] is not None for x in rows),
                 changed=sum(x["match"] is False for x in rows),
                 latency={k:distribution(x[k] for x in rows)
                          for k in ("to_cmd_ms","to_ack_ms","total_ms")},
                 detection_states=dict(Counter(r["base_state"] for r in rows)),
                 forward=sum(r["base_v"]>0 for r in rows),
                 turn_left=sum(r["base_w"]>0 for r in rows),
                 turn_right=sum(r["base_w"]<0 for r in rows),
                 fps=round((len(rows)-1)/rows[-1]["sec"],3),
                 targets=sum(r["width"] is not None for r in rows),
                 at_limit=sum(bool(r["at_limit"]) for r in rows),
                 motor_active=sum(bool(r["left"] or r["right"]) for r in rows),
                 over_400=sum((r["total_ms"] or 0)>=400 for r in rows),
                 ema=metrics(rows,"ema"), slow=metrics(rows,"slow"),
                 base=metrics(rows,"base"), trial=metrics(rows,"trial"))
    return stats, rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=ARCHIVE)
    parser.add_argument("--out", type=Path, default=HERE / "results")
    args = parser.parse_args()
    from experiments import verify, publish
    stats, rows = analyze(args.input)
    checks = verify(rows, Candidate, LEASE)
    stats["checks"] = checks
    out = args.out.resolve()
    if HERE not in out.parents:
        parser.error("choose a new output directory inside offline_lab")
    if out.exists() and args.out == HERE/"results":
        import tempfile
        out = Path(tempfile.mkdtemp(prefix="rerun-",dir=HERE))
    else:
        out.mkdir(parents=True, exist_ok=False)
    publish(stats,rows,out)
    with (out/"frames.csv").open("x", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)
    summary = json.dumps(stats, indent=2)
    (out/"summary.json").write_text(summary, encoding="utf-8")
    template = (HERE/"report.html.in").read_text(encoding="utf-8")
    html = template.replace("/*STATS*/", summary).replace("/*ROWS*/",json.dumps(rows,allow_nan=False))
    (out/"report.html").write_text(html, encoding="utf-8")
    print(summary)
    print(out/"report.html")


if __name__ == "__main__":
    main()
