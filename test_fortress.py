import contextlib
import io
import tempfile
import threading
import unittest
from pathlib import Path
from unittest import mock

import alerts
import process_sentinel
import tarpit


class AlertTests(unittest.TestCase):
    def test_send_alert_prints_and_appends_to_log(self):
        with tempfile.TemporaryDirectory() as directory:
            log_file = Path(directory) / "fortress.log"
            output = io.StringIO()
            with mock.patch.object(alerts, "LOG_FILE", log_file):
                with contextlib.redirect_stdout(output):
                    line = alerts.send_alert("test event")

            self.assertIn("test event", line)
            self.assertEqual(output.getvalue(), line + "\n")
            self.assertEqual(log_file.read_text(encoding="utf-8"), line + "\n")

    def test_send_alert_reports_log_write_failure_without_raising(self):
        output = io.StringIO()
        with mock.patch.object(alerts, "LOG_FILE", Path("/tmp/fortress-test.log")):
            with mock.patch.object(Path, "open", side_effect=OSError("read-only")):
                with contextlib.redirect_stdout(output):
                    line = alerts.send_alert("test event")

        self.assertIn("test event", output.getvalue())
        self.assertIn("Unable to write alert log: read-only", output.getvalue())
        self.assertTrue(line.endswith("test event"))


class ProcessSentinelTests(unittest.TestCase):
    def test_reads_processes_and_detects_suspicious_names(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            safe_process = root / "20"
            safe_process.mkdir()
            (safe_process / "comm").write_text("python\n", encoding="utf-8")
            (safe_process / "cmdline").write_bytes(b"python\x00app.py\x00")

            suspicious_process = root / "10"
            suspicious_process.mkdir()
            (suspicious_process / "comm").write_text("ncat\n", encoding="utf-8")
            (suspicious_process / "cmdline").write_bytes(b"ncat\x00-l\x00")

            processes = process_sentinel.read_processes(directory)

        self.assertEqual([process["pid"] for process in processes], [10, 20])
        self.assertEqual(process_sentinel.detect_anomalies(processes), [processes[0]])

    def test_unavailable_proc_directory_returns_empty_list(self):
        with tempfile.TemporaryDirectory() as directory:
            with mock.patch.object(
                process_sentinel.os, "listdir", side_effect=PermissionError
            ):
                self.assertEqual(process_sentinel.read_processes(directory), [])

    def test_process_file_io_errors_skip_that_process(self):
        with tempfile.TemporaryDirectory() as directory:
            (Path(directory) / "42").mkdir()
            with mock.patch("builtins.open", side_effect=OSError("I/O error")):
                self.assertEqual(process_sentinel.read_processes(directory), [])


class TarpitTests(unittest.TestCase):
    def test_connection_sends_banner_and_closes_after_client_disconnects(self):
        client, server = tarpit.socket.socketpair()
        client.settimeout(2)
        worker = threading.Thread(
            target=tarpit.tarpit_connection,
            args=(server, None),
            kwargs={"delay": 0, "banner": b"FORTRESS\n"},
        )
        worker.start()
        try:
            self.assertEqual(client.recv(64), b"FORTRESS\n")
            client.sendall(b"request")
            client.shutdown(tarpit.socket.SHUT_WR)
            self.assertEqual(client.recv(1), b"")
            worker.join(timeout=2)
            self.assertFalse(worker.is_alive())
        finally:
            client.close()
            worker.join(timeout=2)

    def test_rejects_invalid_port_and_connection_limit(self):
        with self.assertRaises(ValueError):
            tarpit.start_tarpit(port=-1)
        with self.assertRaises(ValueError):
            tarpit.start_tarpit(max_connections=0)
        with self.assertRaises(ValueError):
            tarpit.start_tarpit(port=True)
        with self.assertRaises(ValueError):
            tarpit.start_tarpit(max_connections=True)

    def test_socket_is_closed_when_server_setup_fails(self):
        with mock.patch.object(tarpit.socket, "socket") as create_socket:
            server = create_socket.return_value
            server.bind.side_effect = OSError("address unavailable")
            with self.assertRaisesRegex(OSError, "address unavailable"):
                tarpit.start_tarpit()

        server.close.assert_called_once_with()


if __name__ == "__main__":
    unittest.main()
