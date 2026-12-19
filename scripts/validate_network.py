#!/usr/bin/env python3
"""Static network design and configuration validator.

Validates network/network_spec.json and generated Cisco IOS configs in configs/.
IMPORTANT: This tool performs static design/config validation only.
Actual packet forwarding, DHCP leases, and ACL hits must be verified manually
in Cisco Packet Tracer.
"""

from __future__ import annotations

import argparse
import ipaddress
import json
import sys
from pathlib import Path
from typing import Any


ROOT_DIR = Path(__file__).resolve().parent.parent
DEFAULT_SPEC_PATH = ROOT_DIR / "network" / "network_spec.json"


def load_spec(spec_path: Path = DEFAULT_SPEC_PATH) -> dict[str, Any]:
    with spec_path.open("r", encoding="utf-8") as fh:
        return json.load(fh)


def evaluate_acl(
    rules: list[dict[str, Any]],
    src_ip: str,
    dst_ip: str,
    protocol: str = "ip",
) -> tuple[str, int | None]:
    """Evaluate a named extended IPv4 ACL in sequential order.

    Returns (action, matched_seq). Falls back to implicit deny if no rule matches.
    """
    src = ipaddress.IPv4Address(src_ip)
    dst = ipaddress.IPv4Address(dst_ip)

    for rule in rules:
        rule_proto = rule["protocol"].lower()
        if rule_proto not in ("ip", protocol.lower()):
            continue

        if "source_cidr" in rule:
            src_match = src in ipaddress.IPv4Network(rule["source_cidr"], strict=True)
        elif rule.get("source") == "any":
            src_match = True
        elif rule.get("source", "").startswith("host "):
            src_match = src == ipaddress.IPv4Address(rule["source"].split()[1])
        else:
            src_match = False

        if "destination_cidr" in rule:
            dst_match = dst in ipaddress.IPv4Network(rule["destination_cidr"], strict=True)
        elif rule.get("destination") == "any":
            dst_match = True
        elif rule.get("destination", "").startswith("host "):
            dst_match = dst == ipaddress.IPv4Address(rule["destination"].split()[1])
        else:
            dst_match = False

        if src_match and dst_match:
            return rule["action"].lower(), rule.get("seq")

    return "deny", None


def validate_subnets(spec: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    addr = spec["addressing"]
    base_net = ipaddress.IPv4Network(addr["base_network"], strict=True)
    expected_prefix = addr["subnet_prefix_length"]
    expected_mask = addr["subnet_mask"]

    allocated_networks: list[tuple[str, ipaddress.IPv4Network]] = []

    for vlan in spec["vlans"]:
        label = f"VLAN {vlan['id']} ({vlan['department']})"
        try:
            net = ipaddress.IPv4Network(vlan["cidr"], strict=True)
        except ValueError as exc:
            errors.append(f"{label}: invalid CIDR '{vlan['cidr']}': {exc}")
            continue

        if net.prefixlen != expected_prefix:
            errors.append(
                f"{label}: prefix /{net.prefixlen} does not match expected /{expected_prefix}"
            )
        if str(net.netmask) != expected_mask:
            errors.append(
                f"{label}: netmask {net.netmask} does not match expected {expected_mask}"
            )
        if not net.subnet_of(base_net):
            errors.append(f"{label}: subnet {net} is outside base network {base_net}")
        if str(net.network_address) != vlan["network"]:
            errors.append(
                f"{label}: network address '{vlan['network']}' != computed '{net.network_address}'"
            )
        if str(net.broadcast_address) != vlan["broadcast"]:
            errors.append(
                f"{label}: broadcast address '{vlan['broadcast']}' != computed '{net.broadcast_address}'"
            )
        if net.num_addresses != addr["block_size"]:
            errors.append(
                f"{label}: block size {net.num_addresses} != expected {addr['block_size']}"
            )

        allocated_networks.append((label, net))

    reserved = addr.get("reserved_subnet")
    if reserved:
        try:
            res_net = ipaddress.IPv4Network(reserved["cidr"], strict=True)
            if not res_net.subnet_of(base_net):
                errors.append(f"Reserved subnet {res_net} is outside base network {base_net}")
            if str(res_net.network_address) != reserved["network"]:
                errors.append(
                    f"Reserved subnet network '{reserved['network']}' != '{res_net.network_address}'"
                )
            if str(res_net.broadcast_address) != reserved["broadcast"]:
                errors.append(
                    f"Reserved subnet broadcast '{reserved['broadcast']}' != '{res_net.broadcast_address}'"
                )
            allocated_networks.append((reserved["name"], res_net))
        except ValueError as exc:
            errors.append(f"Reserved subnet invalid CIDR '{reserved['cidr']}': {exc}")

    # Pairwise overlap check
    for i in range(len(allocated_networks)):
        name_a, net_a = allocated_networks[i]
        for j in range(i + 1, len(allocated_networks)):
            name_b, net_b = allocated_networks[j]
            if net_a.overlaps(net_b):
                errors.append(f"Subnet overlap detected: {name_a} ({net_a}) overlaps {name_b} ({net_b})")

    return errors


def validate_gateways_dhcp_and_ips(spec: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    seen_ips: dict[str, str] = {}

    for vlan in spec["vlans"]:
        label = f"VLAN {vlan['id']} ({vlan['department']})"
        try:
            net = ipaddress.IPv4Network(vlan["cidr"], strict=True)
        except ValueError:
            continue

        gw = ipaddress.IPv4Address(vlan["gateway"])
        hosts = list(net.hosts())
        if gw not in hosts:
            errors.append(f"{label}: gateway {gw} is not a usable host in {net}")
        elif gw != hosts[0]:
            errors.append(f"{label}: gateway {gw} is not the first usable host ({hosts[0]})")

        if str(gw) in seen_ips:
            errors.append(f"Duplicate IP {gw}: used by {seen_ips[str(gw)]} and {label} gateway")
        else:
            seen_ips[str(gw)] = f"{label} gateway"

        dhcp = vlan["dhcp"]
        if dhcp.get("enabled"):
            ex_start = ipaddress.IPv4Address(dhcp["excluded_start"])
            ex_end = ipaddress.IPv4Address(dhcp["excluded_end"])
            pool_start = ipaddress.IPv4Address(dhcp["range_start"])
            pool_end = ipaddress.IPv4Address(dhcp["range_end"])

            if ex_start > ex_end:
                errors.append(f"{label}: DHCP excluded_start {ex_start} > excluded_end {ex_end}")
            if pool_start > pool_end:
                errors.append(f"{label}: DHCP range_start {pool_start} > range_end {pool_end}")

            for ip_name, ip_val in [
                ("excluded_start", ex_start),
                ("excluded_end", ex_end),
                ("range_start", pool_start),
                ("range_end", pool_end),
            ]:
                if ip_val not in hosts:
                    errors.append(f"{label}: DHCP {ip_name} ({ip_val}) is not a usable host in {net}")

            if not (ex_start <= gw <= ex_end):
                errors.append(f"{label}: gateway {gw} is not within DHCP excluded range {ex_start}-{ex_end}")

            if max(ex_start, pool_start) <= min(ex_end, pool_end):
                errors.append(
                    f"{label}: DHCP excluded range {ex_start}-{ex_end} overlaps pool range {pool_start}-{pool_end}"
                )

            pool_size = int(pool_end) - int(pool_start) + 1
            dhcp_hosts = [h for h in vlan.get("hosts", []) if h.get("ip_mode") == "dhcp"]
            if len(dhcp_hosts) > pool_size:
                errors.append(
                    f"{label}: {len(dhcp_hosts)} DHCP clients exceed pool size {pool_size}"
                )

        # Static host IP checks
        for host in vlan.get("hosts", []):
            if host.get("ip_mode") == "static":
                sip = ipaddress.IPv4Address(host["static_ip"])
                if sip not in hosts:
                    errors.append(f"{label}: static host {host['name']} IP {sip} is not a usable host in {net}")
                if str(sip) in seen_ips:
                    errors.append(f"Duplicate IP {sip}: used by {seen_ips[str(sip)]} and {host['name']}")
                else:
                    seen_ips[str(sip)] = host["name"]

                if host.get("gateway") != vlan["gateway"]:
                    errors.append(
                        f"{label}: static host {host['name']} gateway {host.get('gateway')} != {vlan['gateway']}"
                    )
                if host.get("subnet_mask") != str(net.netmask):
                    errors.append(
                        f"{label}: static host {host['name']} mask {host.get('subnet_mask')} != {net.netmask}"
                    )

    return errors


def validate_vlans_and_ports(spec: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    vlan_ids: list[int] = [v["id"] for v in spec["vlans"]]
    if len(vlan_ids) != len(set(vlan_ids)):
        errors.append("Duplicate VLAN IDs detected in specification")

    valid_vlans = set(vlan_ids)
    switch_map = {s["hostname"]: s for s in spec["devices"]["switches"]}

    for sw in spec["devices"]["switches"]:
        seen_ports: set[str] = set()
        for vid in sw["vlans"]:
            if vid not in valid_vlans:
                errors.append(f"Switch {sw['hostname']}: defines unknown VLAN {vid}")
        for trunk in sw["trunks"]:
            if trunk["interface"] in seen_ports:
                errors.append(f"Switch {sw['hostname']}: duplicate port assignment {trunk['interface']}")
            seen_ports.add(trunk["interface"])
            for vid in trunk["allowed_vlans"]:
                if vid not in valid_vlans:
                    errors.append(
                        f"Switch {sw['hostname']} {trunk['interface']}: trunk allows unknown VLAN {vid}"
                    )
        for port in sw["access_ports"]:
            if port["interface"] in seen_ports:
                errors.append(f"Switch {sw['hostname']}: duplicate port assignment {port['interface']}")
            seen_ports.add(port["interface"])
            if port["vlan"] not in valid_vlans:
                errors.append(
                    f"Switch {sw['hostname']} {port['interface']}: assigns unknown VLAN {port['vlan']}"
                )
            if port["vlan"] not in sw["vlans"]:
                errors.append(
                    f"Switch {sw['hostname']} {port['interface']}: VLAN {port['vlan']} not in switch VLAN list"
                )

    for vlan in spec["vlans"]:
        sw_name = vlan["switch"]
        if sw_name not in switch_map:
            errors.append(f"VLAN {vlan['id']}: references unknown switch '{sw_name}'")
            continue
        sw_access = {p["interface"]: p["vlan"] for p in switch_map[sw_name]["access_ports"]}
        for port in vlan["access_ports"]:
            if port not in sw_access:
                errors.append(f"VLAN {vlan['id']}: port {sw_name} {port} missing from switch access_ports")
            elif sw_access[port] != vlan["id"]:
                errors.append(
                    f"VLAN {vlan['id']}: port {sw_name} {port} mapped to VLAN {sw_access[port]} on switch"
                )

    # Verify total link count matches expected 16 (3 trunks + 12 clients + 1 server)
    links = spec.get("links", [])
    if len(links) != 16:
        errors.append(f"Expected 16 physical links per proposal, found {len(links)}")

    return errors


def validate_acl_policy(spec: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    acl = spec["acl"]
    server_ip = acl["protected_server_ip"]
    rules = acl["rules"]

    for vlan in spec["vlans"]:
        policy = vlan["records_access"]
        if policy == "server_vlan":
            continue

        sample_src = vlan["dhcp"]["range_start"] if vlan["dhcp"].get("enabled") else vlan["gateway"]
        actual_action, matched_seq = evaluate_acl(rules, sample_src, server_ip, protocol="ip")
        if actual_action != policy:
            errors.append(
                f"ACL mismatch for VLAN {vlan['id']} ({vlan['department']}): "
                f"src={sample_src} dst={server_ip} expected={policy} got={actual_action} (seq={matched_seq})"
            )

    # Reserved subnet must also be denied
    reserved_cidr = spec["addressing"]["reserved_subnet"]["cidr"]
    res_src = str(next(ipaddress.IPv4Network(reserved_cidr, strict=True).hosts()))
    res_action, res_seq = evaluate_acl(rules, res_src, server_ip, protocol="ip")
    if res_action != "deny":
        errors.append(
            f"ACL mismatch for reserved subnet ({res_src}): expected=deny got={res_action} (seq={res_seq})"
        )

    return errors


def validate_generated_configs(spec: dict[str, Any], root_dir: Path = ROOT_DIR) -> list[str]:
    errors: list[str] = []

    # Router checks
    router = spec["devices"]["router"]
    router_cfg_path = root_dir / router["config_file"]
    if not router_cfg_path.exists():
        errors.append(f"Missing router config file: {router_cfg_path}")
    else:
        content = router_cfg_path.read_text(encoding="utf-8")
        required_router_lines = [
            f"hostname {router['hostname']}",
            f"interface {router['trunk_interface']}",
            f"ip access-list extended {spec['acl']['name']}",
            f"ip access-group {spec['acl']['name']} {spec['acl']['direction']}",
        ]
        for vlan in spec["vlans"]:
            required_router_lines.append(f"interface {router['trunk_interface']}.{vlan['id']}")
            required_router_lines.append(f"encapsulation dot1Q {vlan['id']}")
            required_router_lines.append(
                f"ip address {vlan['gateway']} {spec['addressing']['subnet_mask']}"
            )
            dhcp = vlan["dhcp"]
            if dhcp.get("enabled"):
                required_router_lines.append(
                    f"ip dhcp excluded-address {dhcp['excluded_start']} {dhcp['excluded_end']}"
                )
                required_router_lines.append(f"ip dhcp pool {dhcp['pool_name']}")
                required_router_lines.append(f"default-router {vlan['gateway']}")

        for snippet in required_router_lines:
            if snippet not in content:
                errors.append(f"{router['config_file']}: missing expected line '{snippet}'")

    # Switch checks
    for sw in spec["devices"]["switches"]:
        sw_cfg_path = root_dir / sw["config_file"]
        if not sw_cfg_path.exists():
            errors.append(f"Missing switch config file: {sw_cfg_path}")
            continue
        content = sw_cfg_path.read_text(encoding="utf-8")
        required_sw_lines = [f"hostname {sw['hostname']}"]
        for vid in sw["vlans"]:
            required_sw_lines.append(f"vlan {vid}")
        for trunk in sw["trunks"]:
            allowed = ",".join(str(v) for v in trunk["allowed_vlans"])
            required_sw_lines.append(f"interface {trunk['interface']}")
            required_sw_lines.append(f"switchport trunk allowed vlan {allowed}")
        for port in sw["access_ports"]:
            required_sw_lines.append(f"interface {port['interface']}")
            required_sw_lines.append(f"switchport access vlan {port['vlan']}")

        for snippet in required_sw_lines:
            if snippet not in content:
                errors.append(f"{sw['config_file']}: missing expected line '{snippet}'")

    return errors


def validate_all(spec: dict[str, Any], root_dir: Path = ROOT_DIR) -> dict[str, list[str]]:
    return {
        "subnets": validate_subnets(spec),
        "gateways_dhcp_ips": validate_gateways_dhcp_and_ips(spec),
        "vlans_ports": validate_vlans_and_ports(spec),
        "acl_policy": validate_acl_policy(spec),
        "config_consistency": validate_generated_configs(spec, root_dir),
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Validate Hospital Departmental Network specification and configs."
    )
    parser.add_argument(
        "--spec",
        type=Path,
        default=DEFAULT_SPEC_PATH,
        help="Path to network_spec.json",
    )
    parser.add_argument(
        "--root",
        type=Path,
        default=ROOT_DIR,
        help="Project root containing configs/",
    )
    args = parser.parse_args()

    spec = load_spec(args.spec)
    results = validate_all(spec, args.root)

    print("Hospital Departmental Network - Static Validation Report")
    print("=" * 56)
    total_errors = 0
    for category, errs in results.items():
        status = "PASS" if not errs else f"FAIL ({len(errs)} error(s))"
        print(f"  [{status}] {category}")
        for err in errs:
            print(f"      - {err}")
        total_errors += len(errs)

    print("=" * 56)
    if total_errors == 0:
        print("Result: ALL STATIC CHECKS PASSED")
        print("Note: Dynamic connectivity, DHCP leases, and ACL hits remain")
        print("      PENDING MANUAL VERIFICATION in Cisco Packet Tracer.")
        return 0

    print(f"Result: FAILED ({total_errors} total error(s))")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
