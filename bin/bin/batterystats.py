#!/usr/bin/env python3

from pathlib import Path

POWER_SUPPLY = Path("/sys/class/power_supply")


def read_uevent(device_dir: Path) -> dict[str, str]:
    uevent = device_dir / "uevent"
    try:
        text = uevent.read_text()
    except OSError:
        return {}
    props: dict[str, str] = {}
    for line in text.splitlines():
        if "=" in line:
            key, value = line.split("=", 1)
            props[key.strip()] = value.strip()
    return props


def status_icon(status: str) -> str:
    return {
        "Charging": "🔺",
        "Discharging": "🔻",
        "Not charging": "🔸",
        "Full": "🔹",
    }.get(status, "?")


def remaining_battery_percentage(props: dict[str, str]) -> str:
    if "POWER_SUPPLY_ENERGY_NOW" in props and "POWER_SUPPLY_ENERGY_FULL" in props:
        full = int(props["POWER_SUPPLY_ENERGY_FULL"])
        now = int(props["POWER_SUPPLY_ENERGY_NOW"])
    elif "POWER_SUPPLY_CHARGE_NOW" in props and "POWER_SUPPLY_CHARGE_FULL" in props:
        full = int(props["POWER_SUPPLY_CHARGE_FULL"])
        now = int(props["POWER_SUPPLY_CHARGE_NOW"])
    else:
        return "?"
    if full <= 0:
        return "?"
    return f"{now / full * 100:.1f}"


def laptop_battery() -> str | None:
    for d in sorted(POWER_SUPPLY.glob("BAT*")):
        props = read_uevent(d)
        if not props or "POWER_SUPPLY_STATUS" not in props:
            continue
        icon = status_icon(props["POWER_SUPPLY_STATUS"])
        percentage = remaining_battery_percentage(props)
        return f"{icon} {percentage}%"
    return None


def format_mouse_battery(capacity: int, status: str) -> str:
    charging = status == "Charging"
    label = f"󰍽 ⚡{capacity}%" if charging else f"󰍽 {capacity}%"
    if not charging:
        if capacity <= 10:
            return f"#[fg=brightred,bold]{label}#[fg=brightwhite,nobold]"
        if capacity <= 20:
            return f"#[fg=brightyellow]{label}#[fg=brightwhite]"
    return label


def mouse_battery() -> str | None:
    for d in sorted(POWER_SUPPLY.glob("hidpp_battery_*")):
        props = read_uevent(d)
        if not props:
            continue
        if props.get("POWER_SUPPLY_ONLINE") == "0":
            continue
        raw_capacity = props.get("POWER_SUPPLY_CAPACITY")
        if raw_capacity is None:
            continue
        try:
            capacity = int(raw_capacity)
        except ValueError:
            continue
        status = props.get("POWER_SUPPLY_STATUS", "")
        return format_mouse_battery(capacity, status)
    return None


def main() -> None:
    parts = [p for p in (laptop_battery(), mouse_battery()) if p]
    if parts:
        print(" ".join(parts) + " ")


if __name__ == "__main__":
    main()
