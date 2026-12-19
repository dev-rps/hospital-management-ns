"""Unit tests for Hospital Departmental Network static validation.

Covers both positive (valid baseline) and negative (intentionally broken)
test cases to confirm the validator catches design and configuration defects.
"""

from __future__ import annotations

import copy
import sys
import tempfile
import unittest
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = ROOT_DIR / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import generate_configs  # noqa: E402
import validate_network  # noqa: E402


class TestNetworkValidationPositive(unittest.TestCase):
    def setUp(self) -> None:
        self.spec = validate_network.load_spec(ROOT_DIR / "network" / "network_spec.json")

    def test_all_static_checks_pass(self) -> None:
        results = validate_network.validate_all(self.spec, ROOT_DIR)
        for category, errors in results.items():
            self.assertEqual(errors, [], f"Unexpected errors in {category}: {errors}")

    def test_subnet_count_and_non_overlap(self) -> None:
        self.assertEqual(len(self.spec["vlans"]), 7)
        self.assertEqual(validate_network.validate_subnets(self.spec), [])

    def test_acl_permits_clinical_departments(self) -> None:
        rules = self.spec["acl"]["rules"]
        server_ip = self.spec["acl"]["protected_server_ip"]
        for ip in ("192.168.10.10", "192.168.10.42", "192.168.10.74"):
            action, seq = validate_network.evaluate_acl(rules, ip, server_ip)
            self.assertEqual(action, "permit", f"Expected permit for {ip}")
            self.assertIsNotNone(seq)

    def test_acl_denies_non_clinical_departments(self) -> None:
        rules = self.spec["acl"]["rules"]
        server_ip = self.spec["acl"]["protected_server_ip"]
        for ip in ("192.168.10.106", "192.168.10.138", "192.168.10.170", "192.168.10.225"):
            action, seq = validate_network.evaluate_acl(rules, ip, server_ip)
            self.assertEqual(action, "deny", f"Expected deny for {ip}")
            self.assertIsNotNone(seq)

    def test_config_generation_is_reproducible(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_root = Path(tmpdir)
            generate_configs.generate_all(ROOT_DIR / "network" / "network_spec.json", tmp_root)
            errors = validate_network.validate_generated_configs(self.spec, tmp_root)
            self.assertEqual(errors, [])


class TestNetworkValidationNegative(unittest.TestCase):
    def setUp(self) -> None:
        self.spec = validate_network.load_spec(ROOT_DIR / "network" / "network_spec.json")

    def test_detects_overlapping_subnets(self) -> None:
        bad = copy.deepcopy(self.spec)
        bad["vlans"][1]["cidr"] = "192.168.10.0/27"
        errors = validate_network.validate_subnets(bad)
        self.assertTrue(any("overlap" in err.lower() for err in errors))

    def test_detects_invalid_broadcast_address(self) -> None:
        bad = copy.deepcopy(self.spec)
        bad["vlans"][0]["broadcast"] = "192.168.10.30"
        errors = validate_network.validate_subnets(bad)
        self.assertTrue(any("broadcast" in err.lower() for err in errors))

    def test_detects_wrong_gateway(self) -> None:
        bad = copy.deepcopy(self.spec)
        bad["vlans"][0]["gateway"] = "192.168.10.2"
        errors = validate_network.validate_gateways_dhcp_and_ips(bad)
        self.assertTrue(any("first usable host" in err.lower() for err in errors))

    def test_detects_dhcp_exclusion_overlap(self) -> None:
        bad = copy.deepcopy(self.spec)
        bad["vlans"][0]["dhcp"]["excluded_end"] = "192.168.10.12"
        errors = validate_network.validate_gateways_dhcp_and_ips(bad)
        self.assertTrue(any("overlaps pool range" in err.lower() for err in errors))

    def test_detects_duplicate_static_ip(self) -> None:
        bad = copy.deepcopy(self.spec)
        # Set Records Server IP equal to its own gateway IP
        bad["vlans"][6]["hosts"][0]["static_ip"] = "192.168.10.193"
        errors = validate_network.validate_gateways_dhcp_and_ips(bad)
        self.assertTrue(any("duplicate ip" in err.lower() for err in errors))

    def test_detects_unknown_vlan_on_switch_port(self) -> None:
        bad = copy.deepcopy(self.spec)
        bad["devices"]["switches"][1]["access_ports"][0]["vlan"] = 99
        errors = validate_network.validate_vlans_and_ports(bad)
        self.assertTrue(any("unknown vlan 99" in err.lower() for err in errors))

    def test_detects_permissive_acl_defect(self) -> None:
        bad = copy.deepcopy(self.spec)
        # Flip Pharmacy (VLAN 40) rule from deny to permit
        bad["acl"]["rules"][3]["action"] = "permit"
        errors = validate_network.validate_acl_policy(bad)
        self.assertTrue(any("pharmacy" in err.lower() for err in errors))

    def test_detects_missing_config_line(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_root = Path(tmpdir)
            generate_configs.generate_all(ROOT_DIR / "network" / "network_spec.json", tmp_root)
            router_cfg = tmp_root / self.spec["devices"]["router"]["config_file"]
            text = router_cfg.read_text(encoding="utf-8")
            text = text.replace("ip access-group ACL_RECORDS_OUT out", "")
            router_cfg.write_text(text, encoding="utf-8")
            errors = validate_network.validate_generated_configs(self.spec, tmp_root)
            self.assertTrue(any("ip access-group" in err for err in errors))


if __name__ == "__main__":
    unittest.main(verbosity=2)
