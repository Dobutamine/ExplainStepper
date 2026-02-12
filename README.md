# ExplainStepper

Python project to control a stepper motor through a Phidget interface.

## Features

- Connect to a Phidget Stepper channel
- Configure acceleration, velocity, and current limit
- Engage/disengage motor
- Move to absolute positions
- Interactive CLI for testing and manual control

## Install

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Run

```bash
python stepper_cli.py --serial 123456 --channel 0
```

Optional VINT args:

```bash
python stepper_cli.py --serial 123456 --channel 0 --hub-port 1
```

## CLI commands

- `help`
- `engage`
- `disengage`
- `move <steps>`
- `vel <value>`
- `acc <value>`
- `current <amps>`
- `stop`
- `home`
- `status`
- `quit`

## Notes

- Units (steps/velocity/acceleration) depend on your Phidget hardware configuration.
- Start with conservative current/velocity settings to avoid skipped steps.
- Keep emergency stop procedures in place when testing with real hardware.
