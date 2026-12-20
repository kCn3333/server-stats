import tempfile
import unittest
from pathlib import Path
from xml.etree import ElementTree

from app.host import host_identity, running_containers
from app.svg import render_svg


class BadgeTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)

    def test_identity(self):
        self.assertEqual(host_identity(self.root), (None, None))
        (self.root / "hostname").write_text("server\n")
        (self.root / "os-release").write_text('NAME="Ubuntu"\nVERSION_ID="26.04"\n')
        self.assertEqual(host_identity(self.root), ("Ubuntu 26.04", "server"))

    def test_docker(self):
        self.assertIsNone(running_containers(self.root))
        (self.root / "cgroup.controllers").touch()
        system = self.root / "system.slice"
        (system / "docker.service").mkdir(parents=True)
        self.assertEqual(running_containers(self.root), 0)
        for key, populated, frozen in [("a", 1, 0), ("b", 1, 1), ("c", 0, 0)]:
            scope = system / f"docker-{key * 64}.scope"
            scope.mkdir()
            (scope / "cgroup.events").write_text(f"populated {populated}\nfrozen {frozen}\n")
        self.assertEqual(running_containers(self.root), 1)
        (scope / "cgroup.events").write_text("invalid")
        self.assertIsNone(running_containers(self.root))

    def test_debian_badge_keeps_full_name_in_metrics(self):
        metrics = dict(os="Debian GNU/Linux 13", hostname="oracle",
                       cpu={"percent": 1}, ram={"percent": 2},
                       temperature={"cpu_avg": 30}, uptime_human="1d 0h 0m")
        svg = ElementTree.fromstring(render_svg(metrics))
        self.assertEqual("".join(svg.find("{*}text").itertext()), "OS: Debian 13")
        icon = svg.find("{*}g[@id='os-icon']")
        self.assertIsNotNone(icon.find("{*}path"))
        self.assertEqual(icon.get("fill"), svg.find("{*}text").get("fill"))
        self.assertEqual(metrics["os"], "Debian GNU/Linux 13")

    def test_distribution_icons(self):
        metrics = dict(cpu={"percent": 1}, ram={"percent": 2},
                       temperature={"cpu_avg": 30}, uptime_human="1d 0h 0m")
        icons = set()
        for name in ("Debian 13", "Ubuntu 26.04", "Arch Linux", "Fedora 45", "Unknown"):
            svg = ElementTree.fromstring(render_svg(dict(metrics, os=name)))
            self.assertEqual("".join(svg.find("{*}text").itertext()), f"OS: {name}")
            icons.add(ElementTree.tostring(svg.find("{*}g[@id='os-icon']")))
        self.assertEqual(len(icons), 5)

    def test_header(self):
        metrics = dict(cpu={"percent": 1}, ram={"percent": 2},
                       temperature={"cpu_avg": 30}, uptime_human="1d 0h 0m")
        self.assertIn("Docker: —", render_svg(metrics))
        metrics.update(os="A&B", hostname="<server>" * 4, docker={"running": 0})
        svg = ElementTree.fromstring(render_svg(metrics))
        self.assertEqual(svg.get("viewBox"), "0 0 460 112")
        icon = svg.find("{*}g[@id='docker-icon']")
        self.assertIsNotNone(icon.find("{*}path"))
        header = svg.findall("{*}text")
        self.assertEqual(icon.get("fill"), header[2].get("fill"))
        self.assertEqual("".join(header[0].itertext()), "OS: A&B")
        self.assertEqual(len(header[1].text), 14)
        self.assertTrue(header[1].text.endswith("…"))
        self.assertIn("Docker: 0", "".join(header[2].itertext()))
