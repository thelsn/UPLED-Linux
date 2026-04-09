"""Core Thorlabs UpLED serial driver."""

import glob
import time
from dataclasses import dataclass

import serial

MAX_CURRENT_MA = 1200
MAX_CURRENT_A = MAX_CURRENT_MA / 1000.0


@dataclass
class LEDInfo:
    name: str
    serial_number: str
    current_limit: float
    forward_voltage: float
    wavelength: float


class UpLED:
    """Linux-native Thorlabs UpLED driver via serial (CDC ACM)."""

    def __init__(
        self,
        port: str | None = None,
        allow_non_thorlabs: bool = True,
        current_limit_ma: float = MAX_CURRENT_MA,
    ):
        self._port = port
        self._ser: serial.Serial | None = None
        self._allow_non_thorlabs = allow_non_thorlabs
        self._software_current_limit_a = self._validate_current_limit_ma(current_limit_ma)

    @staticmethod
    def _validate_current_limit_ma(limit_ma: float) -> float:
        if limit_ma <= 0 or limit_ma > MAX_CURRENT_MA:
            raise ValueError(f"current_limit_ma must be between 0 and {MAX_CURRENT_MA} mA")
        return limit_ma / 1000.0

    def __enter__(self):
        self.connect()
        return self

    def __exit__(self, *exc):
        self.disconnect()

    @staticmethod
    def find_device() -> str:
        """Find the Thorlabs UpLED serial port via /dev/serial/by-id."""
        for link in sorted(glob.glob("/dev/serial/by-id/*THORLABS_upLED*")):
            return link
        raise RuntimeError(
            "No Thorlabs UpLED found. Is the device plugged in?\n"
            "  - Check: ls /dev/serial/by-id/*THORLABS*"
        )

    def connect(self):
        if self._ser is not None:
            return
        if self._port is None:
            self._port = self.find_device()
        self._ser = serial.Serial(self._port, baudrate=115200, timeout=1)
        time.sleep(0.1)
        self._ser.reset_input_buffer()
        if self._allow_non_thorlabs:
            self._write("CONFNONTHORLEDY")
            time.sleep(0.05)
        self.off()
        time.sleep(0.05)

    def disconnect(self):
        if self._ser is not None:
            try:
                self.off()
            except Exception:
                pass
            self._ser.close()
            self._ser = None

    def _write(self, cmd: str):
        if self._ser is None:
            raise RuntimeError("Device is not connected.")
        self._ser.write((cmd + "\n").encode())
        self._ser.flush()

    def _query(self, cmd: str) -> str:
        """Send a query and return the value part of the 'status,value' response."""
        if self._ser is None:
            raise RuntimeError("Device is not connected.")
        self._ser.reset_input_buffer()
        self._write(cmd)
        raw = self._ser.readline().decode().strip()
        if "," in raw:
            return raw.split(",", 1)[1]
        return raw

    def on(self):
        self._write("LED1")

    def off(self):
        self._write("LED0")

    def is_on(self) -> bool:
        return self._query("LED?") == "1"

    @property
    def current(self) -> float:
        """Get current setpoint in amps."""
        return float(self._query("ILED?"))

    @current.setter
    def current(self, amps: float):
        """Set current in amps (clamped to the configured software limit)."""
        amps = max(0.0, min(amps, self._software_current_limit_a))
        self._write(f"ILED{amps:.4f}")

    @property
    def software_current_limit(self) -> float:
        """Get configured software current limit in amps."""
        return self._software_current_limit_a

    @property
    def current_limit(self) -> float:
        """Get hardware current limit in amps."""
        return float(self._query("ILEDLIM?"))

    def get_led_info(self) -> LEDInfo:
        limit = self.current_limit
        return LEDInfo(
            name="upLED",
            serial_number=self._port.split("_")[-1].split("-")[0] if self._port else "unknown",
            current_limit=limit,
            forward_voltage=0.0,
            wavelength=0.0,
        )
