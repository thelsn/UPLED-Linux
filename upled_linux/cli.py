"""Command line interface for controlling the UpLED device."""

from .device import MAX_CURRENT_MA, UpLED


def get_current_limit_input() -> float:
    while True:
        raw = input(f"Enter software current limit in mA [default {MAX_CURRENT_MA}]: ").strip()
        if raw == "":
            return float(MAX_CURRENT_MA)
        try:
            ma = float(raw)
        except ValueError:
            print("Invalid number, try again.")
            continue
        if ma <= 0 or ma > MAX_CURRENT_MA:
            print(f"Value must be > 0 and <= {MAX_CURRENT_MA} mA.")
            continue
        return ma


def get_current_input(limit_ma: float) -> float:
    while True:
        raw = input(f"Enter LED current in mA (0-{limit_ma:g}): ").strip()
        try:
            ma = float(raw)
        except ValueError:
            print("Invalid number, try again.")
            continue
        if ma < 0 or ma > limit_ma:
            print(f"Value must be between 0 and {limit_ma:g} mA.")
            continue
        return ma


def main():
    limit_ma = get_current_limit_input()

    with UpLED(current_limit_ma=limit_ma) as led:
        info = led.get_led_info()
        print(f"Connected: {info.name} (S/N: {info.serial_number})")
        print(f"Hardware current limit: {info.current_limit * 1000:.0f} mA")
        print(f"Software current limit: {led.software_current_limit * 1000:.0f} mA")

        while True:
            cmd = input("\nCommands: [on] [off] [set] [status] [quit]\n> ").strip().lower()

            if cmd == "on":
                led.on()
                print(f"LED ON at {led.current * 1000:.1f} mA")

            elif cmd == "off":
                led.off()
                print("LED OFF")

            elif cmd == "set":
                ma = get_current_input(led.software_current_limit * 1000.0)
                led.current = ma / 1000.0
                print(f"Current set to {ma:.1f} mA")

            elif cmd == "status":
                state = "ON" if led.is_on() else "OFF"
                print(f"LED is {state}, current: {led.current * 1000:.1f} mA")

            elif cmd == "quit":
                print("Turning off LED and exiting.")
                break

            else:
                print("Unknown command.")
