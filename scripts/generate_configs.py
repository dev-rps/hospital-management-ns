#!/usr/bin/env python3
"""Generate Cisco IOS configuration files from network/network_spec.json.

Uses only the Python standard library so students can reproduce all device
configurations cleanly without installing external packages.
"""

from __future__ import annotations

import argparse
import ipaddress
import json
from pathlib import Path
from typing import Any


ROOT_DIR = Path(__file__).resolve().parent.parent
DEFAULT_SPEC_PATH = ROOT_DIR / "network" / "network_spec.json"


def load_spec(spec_path: Path = DEFAULT_SPEC_PATH) -> dict[str, Any]:
    with spec_path.open("r", encoding="utf-8") as fh:
        return json.load(fh)


def format_acl_rule(rule: dict[str, Any]) -> str:
    action = rule["action"]
    protocol = rule["protocol"]

    if "source_cidr" in rule:
        src_net = ipaddress.IPv4Network(rule["source_cidr"], strict=True)
        src_part = f"{src_net.network_address} {src_net.hostmask}"
    else:
        src_part = rule["source"]

    if "destination_cidr" in rule:
        dst_net = ipaddress.IPv4Network(rule["destination_cidr"], strict=True)
        dst_part = f"{dst_net.network_address} {dst_net.hostmask}"
    else:
        dst_part = rule["destination"]

    return f" {action} {protocol} {src_part} {dst_part}"


def render_router_config(spec: dict[str, Any]) -> str:
    router = spec["devices"]["router"]
    hostname = router["hostname"]
    trunk_if = router["trunk_interface"]
    mask = spec["addressing"]["subnet_mask"]
    acl = spec["acl"]

    lines: list[str] = [
        "!",
        f"! Hospital Departmental Network - {hostname} ({router['model']})",
        "! Generated from network/network_spec.json",
        "! Do not edit generated values manually; update the spec and regenerate.",
        "!",
        "enable",
        "configure terminal",
        f"hostname {hostname}",
        "no ip domain-lookup",
        "!",
        "! --- DHCP Excluded Addresses (Gateway + 8 Reserved Static IPs per Dept) ---",
    ]

    for vlan in spec["vlans"]:
        dhcp = vlan["dhcp"]
        if dhcp.get("enabled"):
            lines.append(
                f"ip dhcp excluded-address {dhcp['excluded_start']} {dhcp['excluded_end']}"
            )

    lines.extend(["!", "! --- DHCP Pools (Six Departmental LANs) ---"])
    for vlan in spec["vlans"]:
        dhcp = vlan["dhcp"]
        if dhcp.get("enabled"):
            net = ipaddress.IPv4Network(vlan["cidr"], strict=True)
            lines.extend(
                [
                    f"ip dhcp pool {dhcp['pool_name']}",
                    f" network {net.network_address} {net.netmask}",
                    f" default-router {vlan['gateway']}",
                    "!",
                ]
            )

    lines.extend(
        [
            "! --- Physical Trunk Parent Interface ---",
            f"interface {trunk_if}",
            " description 802.1Q Trunk to CORE GigabitEthernet0/1",
            " no ip address",
            " no shutdown",
            "!",
            "! --- Router-on-a-Stick Subinterfaces (VLANs 10-70) ---",
        ]
    )

    for vlan in spec["vlans"]:
        subif = f"{trunk_if}.{vlan['id']}"
        lines.extend(
            [
                f"interface {subif}",
                f" description {vlan['department']} (VLAN {vlan['id']})",
                f" encapsulation dot1Q {vlan['id']}",
                f" ip address {vlan['gateway']} {mask}",
            ]
        )
        if subif == acl["applied_interface"]:
            lines.append(f" ip access-group {acl['name']} {acl['direction']}")
        lines.append("!")

    lines.extend(
        [
            "! --- Named Extended IPv4 ACL for Records Server Protection ---",
            f"ip access-list extended {acl['name']}",
        ]
    )

    for rule in acl["rules"]:
        if rule.get("remark"):
            lines.append(f" remark {rule['remark']}")
        lines.append(format_acl_rule(rule))

    lines.extend(
        [
            "!",
            "end",
            "write memory",
            "",
        ]
    )
    return "\n".join(lines)


def render_switch_config(spec: dict[str, Any], switch: dict[str, Any]) -> str:
    vlan_lookup = {vlan["id"]: vlan for vlan in spec["vlans"]}
    hostname = switch["hostname"]

    lines: list[str] = [
        "!",
        f"! Hospital Departmental Network - {hostname} ({switch['model']})",
        f"! Role: {switch['role']}",
        "! Generated from network/network_spec.json",
        "! Note: Catalyst 2960 supports IEEE 802.1Q only (no encapsulation cmd needed).",
        "!",
        "enable",
        "configure terminal",
        f"hostname {hostname}",
        "no ip domain-lookup",
        "!",
        "! --- VLAN Definitions ---",
    ]

    for vlan_id in switch["vlans"]:
        vlan = vlan_lookup[vlan_id]
        lines.extend(
            [
                f"vlan {vlan_id}",
                f" name {vlan['name']}",
                "!",
            ]
        )

    lines.append("! --- IEEE 802.1Q Trunk Ports ---")
    for trunk in switch["trunks"]:
        allowed = ",".join(str(vid) for vid in trunk["allowed_vlans"])
        lines.extend(
            [
                f"interface {trunk['interface']}",
                f" description {trunk['description']}",
                " switchport mode trunk",
                f" switchport trunk allowed vlan {allowed}",
                " no shutdown",
                "!",
            ]
        )

    lines.append("! --- Access Ports ---")
    for port in switch["access_ports"]:
        lines.extend(
            [
                f"interface {port['interface']}",
                f" description {port['description']}",
                " switchport mode access",
                f" switchport access vlan {port['vlan']}",
                " spanning-tree portfast",
                " no shutdown",
                "!",
            ]
        )

    lines.extend(
        [
            "end",
            "write memory",
            "",
        ]
    )
    return "\n".join(lines)


def generate_all(spec_path: Path = DEFAULT_SPEC_PATH, output_root: Path = ROOT_DIR) -> list[Path]:
    spec = load_spec(spec_path)
    written: list[Path] = []

    router_path = output_root / spec["devices"]["router"]["config_file"]
    router_path.parent.mkdir(parents=True, exist_ok=True)
    router_path.write_text(render_router_config(spec), encoding="utf-8")
    written.append(router_path)

    for switch in spec["devices"]["switches"]:
        switch_path = output_root / switch["config_file"]
        switch_path.parent.mkdir(parents=True, exist_ok=True)
        switch_path.write_text(render_switch_config(spec, switch), encoding="utf-8")
        written.append(switch_path)

    return written


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Generate Cisco IOS configs from network_spec.json"
    )
    parser.add_argument(
        "--spec",
        type=Path,
        default=DEFAULT_SPEC_PATH,
        help="Path to network_spec.json",
    )
    parser.add_argument(
        "--output-root",
        type=Path,
        default=ROOT_DIR,
        help="Root directory where config_file relative paths are written",
    )
    args = parser.parse_args()

    paths = generate_all(args.spec, args.output_root)
    print(f"Generated {len(paths)} configuration files:")
    for path in paths:
        try:
            rel = path.relative_to(ROOT_DIR)
        except ValueError:
            rel = path
        print(f"  - {rel}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
