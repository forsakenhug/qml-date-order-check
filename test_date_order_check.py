import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from date_order_check import findings


class Check(unittest.TestCase):
    def test_taskbar_branches(self):
        self.assertEqual(list(findings('Qt.formatDate(now, vertical ? "dd/MM" : "dd/MM/yyyy")')),
                         [(1, 'dd/MM'), (1, 'dd/MM/yyyy')])

    def test_locale_explicit(self):
        self.assertEqual(list(findings('Qt.locale().toString(now,\n "dddd d MMMM yyyy")')),
                         [(2, 'dddd d MMMM yyyy')])

    def test_locale_style(self):
        self.assertEqual(list(findings('Qt.locale().toString(now, Locale.ShortFormat)')), [])

    def test_iso_style(self):
        self.assertEqual(list(findings('Qt.formatDate(now, "yyyy-MM-dd")')), [])

    def test_comments_and_quotes(self):
        source = '// Qt.formatDate(now, "dd/MM")\n/* Qt.formatDate(now, "d MMM") */\n'
        source += """text: 'Qt.formatDate(now, "dd/MM")'"""
        self.assertEqual(list(findings(source)), [])

    def test_nested(self):
        source = "Qt.formatDate(buildDate(2026, 12, 23), 'dd.MM.yy')"
        self.assertEqual(list(findings(source)), [(1, 'dd.MM.yy')])

    def test_cli(self):
        with tempfile.TemporaryDirectory() as tmp:
            qml = Path(tmp) / "clock.qml"
            qml.write_text('text: Qt.formatDate(now, "dd/MM")', encoding='utf-8')
            command = [sys.executable, str(Path(__file__).with_name('date_order_check.py')), str(qml)]
            result = subprocess.run(command, capture_output=True, text=True)
            self.assertEqual(result.returncode, 1)
            self.assertIn('clock.qml:1:', result.stdout)
            qml.write_text('text: Qt.formatDate(now, Qt.ISODate)', encoding='utf-8')
            self.assertEqual(subprocess.run(command, capture_output=True).returncode, 0)
            missing = [*command[:-1], str(qml.with_name('missing.qml'))]
            self.assertEqual(subprocess.run(missing, capture_output=True).returncode, 2)


if __name__ == "__main__":
    unittest.main()
