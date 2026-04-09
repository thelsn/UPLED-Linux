# UpLED-linux

Small Python package to control a Thorlabs UpLED over serial on Linux.

## WARNING!! 

Unlike the Windows driver, this driver has no way of telling what type of LED you're using PLEASE read the spec sheet for your specific LED and set the current limit accordingly, **YOU HAVE BEEN WARNED**.

## Install

```bash
pip install .
```

## Use as a library

```python
from upled_linux import UpLED

with UpLED(current_limit_ma=900) as led:  # default is 1200 mA
    led.current = 0.2  # amps
    led.on()
```

## Use as a CLI

```bash
upled-linux
```

Or:

```bash
python -m upled_linux
```

The CLI supports: `on`, `off`, `set`, `status`, `quit`.
At startup it prompts for a software current limit (default: `1200` mA).
