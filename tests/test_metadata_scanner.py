import os
import time
import unittest
from unittest import mock

from core import scanner as scanner_module
from core.metadata import MetadataEngine
from core.scanner import SELF_EXCLUDED_NAMES, Scanner, default_workers
from tests.helpers import IsolatedHome


class MetadataTest(IsolatedHome):

    def test_directory_size_count_and_newest_mtime(self):

        base = self.config / "app"
        self.make_file(base / "a", "12345")
        self.make_file(base / "sub/b", "123")
        old = base / "sub/old"
        self.make_file(old, "1")
        os.utime(old, (1000, 1000))
        os.utime(base / "a", (2000, 2000))
        os.utime(base / "sub/b", (3000, 3000))

        meta = MetadataEngine().get(base)

        self.assertTrue(meta.is_dir)
        self.assertEqual(meta.size_bytes, 9)
        self.assertEqual(meta.file_count, 4)         # 3 Dateien + 1 Unterordner
        self.assertEqual(meta.newest_mtime, 3000)

    def test_plain_file(self):

        meta = MetadataEngine().get(self.make_file(self.config / "f", "abc"))

        self.assertFalse(meta.is_dir)
        self.assertEqual((meta.size_bytes, meta.file_count), (3, 1))

    def test_missing_path_returns_none(self):

        self.assertIsNone(MetadataEngine().get(self.config / "nope"))

    def test_symlinks_are_not_followed(self):

        outside = self.home / "outside"
        self.make_file(outside / "huge", "x" * 10_000)
        base = self.config / "app"
        self.make_file(base / "own", "12")
        (base / "dirlink").symlink_to(outside)
        (base / "filelink").symlink_to(outside / "huge")
        (base / "dangling").symlink_to(base / "missing")

        meta = MetadataEngine().get(base)

        self.assertLess(meta.size_bytes, 1000, "Ziele von Links dürfen die Größe nicht aufblähen")
        self.assertEqual(meta.file_count, 4)         # own + 3 Links

    @unittest.skipIf(os.geteuid() == 0, "root kann alles lesen")
    def test_unreadable_subfolder_is_skipped(self):

        base = self.config / "app"
        self.make_file(base / "ok", "123")
        locked = base / "locked"
        self.make_file(locked / "secret", "123456")
        locked.chmod(0)

        try:
            meta = MetadataEngine().get(base)
        finally:
            locked.chmod(0o755)

        self.assertEqual(meta.size_bytes, 3)

    def test_deep_tree_does_not_hit_recursion_limit(self):

        path = self.config / "deep"
        for _ in range(300):
            path = path / "d"
        path.mkdir(parents=True)
        self.make_file(path / "f", "1")

        self.assertEqual(MetadataEngine().get(self.config / "deep").size_bytes, 1)


class ScannerTest(IsolatedHome):

    def build(self, n=30):

        for i in range(n):
            self.make_file(self.config / f"app{i}/data", "x" * (i + 1))
            self.make_file(self.cache / f"app{i}/c", "y")

        self.make_file(self.data / "orphan-detector/own", "z")      # eigener Ordner
        self.make_file(self.data / "Trash/files/x", "z")            # System-Papierkorb

    def signature(self, results):

        return [(r.category, r.path.name, r.metadata.size_bytes, r.metadata.file_count) for r in results]

    def test_parallel_result_is_identical_to_serial(self):

        self.build()

        serial = Scanner().scan(workers=1)
        parallel = Scanner().scan(workers=8)

        self.assertEqual(len(serial), 60)
        self.assertEqual(self.signature(serial), self.signature(parallel))

    def test_order_follows_the_scan_roots(self):

        self.build(5)

        categories = [r.category for r in Scanner().scan(workers=4)]

        self.assertEqual(categories, sorted(categories, key=["config", "cache", "data", "state"].index))

    def test_own_folders_and_trash_are_excluded(self):

        self.build(2)

        names = {r.path.name.lower() for r in Scanner().scan()}

        self.assertFalse(names & SELF_EXCLUDED_NAMES)

    def test_progress_callback_is_monotonic_and_ends_at_total(self):

        self.build(40)
        calls = []

        Scanner().scan(progress_callback=lambda cur, total: calls.append((cur, total)), workers=4)

        self.assertTrue(calls)
        self.assertEqual(calls[-1][0], calls[-1][1])
        self.assertEqual([c[0] for c in calls], sorted(c[0] for c in calls))
        self.assertEqual({c[1] for c in calls}, {Scanner().count_entries()})

    def test_progress_callback_runs_in_the_calling_thread(self):

        import threading

        self.build(10)
        threads = set()

        Scanner().scan(progress_callback=lambda *_: threads.add(threading.get_ident()), workers=4)

        self.assertEqual(threads, {threading.get_ident()})

    def test_one_broken_entry_does_not_stop_the_scan(self):

        self.build(5)

        original = MetadataEngine.get

        def flaky(self, path):
            if path.name == "app2":
                raise RuntimeError("boom")
            return original(self, path)

        with mock.patch.object(MetadataEngine, "get", flaky):
            results = Scanner().scan(workers=3)

        self.assertEqual(len(results), 8)             # 10 Einträge, "app2" fehlt in config und cache

    def test_empty_home(self):

        self.assertEqual(Scanner().scan(), [])

    def test_worker_count_rules(self):

        with mock.patch.dict(os.environ, {scanner_module.WORKERS_ENV: "3"}):
            self.assertEqual(default_workers(), 3)

        with mock.patch.dict(os.environ, {scanner_module.WORKERS_ENV: "abc"}):
            self.assertTrue(4 <= default_workers() <= scanner_module.MAX_WORKERS)

        with mock.patch.dict(os.environ, {scanner_module.WORKERS_ENV: "100000"}):
            self.assertLessEqual(default_workers(), 64)

    def test_parallel_overlaps_slow_io(self):
        """Simuliert langsame Platten: 20 Einträge à 50 ms müssen mit 10 Threads deutlich unter der Serienzeit bleiben."""

        self.build(10)
        original = MetadataEngine.get

        def slow(self, path):
            time.sleep(0.05)
            return original(self, path)

        with mock.patch.object(MetadataEngine, "get", slow):
            start = time.perf_counter()
            Scanner().scan(workers=10)
            parallel = time.perf_counter() - start

        # seriell wären es >= 20 * 0.05 = 1.0 s
        self.assertLess(parallel, 0.6)


if __name__ == "__main__":
    unittest.main()
