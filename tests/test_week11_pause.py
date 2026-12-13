"""Synthetic verifier tests; these fixtures are not VM evidence."""
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import verify_week11_pause as w11
from verify_week9_guest import COUNTERS, UNITS, checksum


def progress(mode, task):
    ext = int(mode == "custom")
    return (f"W9_PROGRESS mode={mode} task={task} policy={7 if ext else 0} ext={ext} "
            f"units={UNITS} checksum={checksum(task+1)}")


def fixture(second=0, digest="a"):
    rows = [f"W9_HOST_BEGIN 2026-12-13T03:00:{second:02d}Z",
            "kernel_week9_lab=isolated-single-vcpu", "7.0.0-14-generic"]
    rows += [f"{digest*64}  /run/{k}" for k in w11.ARTIFACTS]
    rows += ["W11_BOOT disabled seq=0"]
    for seq, mode in enumerate(w11.MODES, 1):
        loader, worker = 100+seq, 200+seq
        trial = f"trial={seq}"
        rows += ['sched_ext: BPF scheduler "kernel_cpu_p0" enabled (partial)',
                 f"W11_BEGIN {trial} mode={mode} prev={seq-1}",
                 f"W11_ATTACHED {trial} seq={seq} loader_pid={loader}",
                 f"W9_TRANSITION phase=attached pid={worker} policy=7 ext=1 units={UNITS} checksum={checksum(9)}",
                 f"W11_WINDOW {trial} loader_pid={loader} state={'T' if mode == 'PAUSE' else 'running'} seq={seq}",
                 progress("default", 0), *(progress("custom", task) for task in range(3))]
        if mode == "PAUSE":
            rows += [f"W11_HELD {trial} loader_pid={loader} state=T seq={seq}"]
        rows += [f"W11_RUNNING {trial} loader_pid={loader} seq={seq}",
                 "W9_STATS " + " ".join(f"{k}=1" for k in COUNTERS),
                 'sched_ext: BPF scheduler "kernel_cpu_p0" disabled (unregistered from user space)',
                 f"W11_FALLBACK {trial} seq={seq}",
                 f"W9_TRANSITION phase=restored pid={worker} policy=7 ext=0 units={UNITS} checksum={checksum(9, 2*UNITS)}",
                 progress("default", 0), f"W11_PASS {trial}"]
    rows += ["W11_COMPLETE seq=2", f"W9_HOST_END 2026-12-13T03:00:{second+1:02d}Z"]
    return "\n".join(rows) + "\n"


class PauseEvidenceTests(unittest.TestCase):
    def test_synthetic_valid_control_and_pause(self):
        trials = w11.parse(fixture())["trials"]
        self.assertEqual([t["paused_without_detach"] for t in trials], [False, True])

    def assert_rejected(self, log):
        with self.assertRaises(ValueError):
            w11.parse(log)

    def test_reject_missing_hold_observation(self):
        self.assert_rejected(fixture().replace("W11_HELD trial=2 loader_pid=102 state=T seq=2\n", ""))

    def test_reject_hold_not_stopped(self):
        self.assert_rejected(fixture().replace("W11_HELD trial=2 loader_pid=102 state=T",
                                              "W11_HELD trial=2 loader_pid=102 state=running"))

    def test_reject_changed_resume_pid(self):
        self.assert_rejected(fixture().replace("W11_RUNNING trial=2 loader_pid=102", "W11_RUNNING trial=2 loader_pid=999"))

    def test_reject_changed_resume_sequence(self):
        self.assert_rejected(fixture().replace("W11_RUNNING trial=2 loader_pid=102 seq=2",
                                              "W11_RUNNING trial=2 loader_pid=102 seq=3"))

    def test_reject_lost_observer_after_detach(self):
        self.assert_rejected(fixture().replace("phase=restored pid=202", "phase=restored pid=303"))

    def test_reject_missing_custom_work(self):
        self.assert_rejected(fixture().replace(progress("custom", 2), progress("custom", 1)))

    def test_cold_boot_scope_and_digest_matching(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp)
            a, b = [path / f"boot-{k}.log" for k in "ab"]
            a.write_text(fixture())
            b.write_text(fixture(5))
            summary = w11.derive(path)
            self.assertEqual(summary["same_pid_restores"], 4)
            self.assertEqual(summary["custom_worker_completions"], 12)
            b.write_text(fixture(5, digest="b"))
            with self.assertRaisesRegex(ValueError, "changed guest artifacts"):
                w11.derive(path)
