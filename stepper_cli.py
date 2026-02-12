#!/usr/bin/env python3
"""
ExplainStepper - interactive CLI for a Phidgets Stepper motor.

Requires:
  pip install Phidget22

Usage:
  python stepper_cli.py --serial 123456 --channel 0
"""

import argparse
import sys
import time

from Phidget22.Devices.Stepper import Stepper
from Phidget22.PhidgetException import PhidgetException


class StepperController:
    def __init__(self, serial=None, channel=0, hub_port=None, is_hub_port_device=False, timeout=5000):
        self.stepper = Stepper()
        self.serial = serial
        self.channel = channel
        self.hub_port = hub_port
        self.is_hub_port_device = is_hub_port_device
        self.timeout = timeout

    def connect(self):
        if self.serial is not None:
            self.stepper.setDeviceSerialNumber(self.serial)
        self.stepper.setChannel(self.channel)

        if self.hub_port is not None:
            self.stepper.setHubPort(self.hub_port)
            self.stepper.setIsHubPortDevice(self.is_hub_port_device)

        self.stepper.openWaitForAttachment(self.timeout)

    def configure(self, acceleration=None, velocity_limit=None, current_limit=None):
        if acceleration is not None:
            self.stepper.setAcceleration(acceleration)
        if velocity_limit is not None:
            self.stepper.setVelocityLimit(velocity_limit)
        if current_limit is not None:
            self.stepper.setCurrentLimit(current_limit)

    def engage(self, value=True):
        self.stepper.setEngaged(value)

    def move_to(self, position):
        self.stepper.setTargetPosition(int(position))

    def set_velocity(self, velocity):
        self.stepper.setVelocityLimit(float(velocity))

    def stop(self):
        self.stepper.setTargetPosition(self.stepper.getPosition())
        self.stepper.setVelocityLimit(0)

    def info(self):
        return {
            "position": self.stepper.getPosition(),
            "target_position": self.stepper.getTargetPosition(),
            "velocity": self.stepper.getVelocity(),
            "velocity_limit": self.stepper.getVelocityLimit(),
            "acceleration": self.stepper.getAcceleration(),
            "current_limit": self.stepper.getCurrentLimit(),
            "engaged": self.stepper.getEngaged(),
        }

    def close(self):
        try:
            self.engage(False)
        except Exception:
            pass
        self.stepper.close()


def print_help():
    print(
        """
Commands:
  help                      Show this help
  engage                    Engage motor (enable power)
  disengage                 Disengage motor (disable power)
  move <steps>              Move to absolute target position (in steps)
  vel <value>               Set velocity limit
  acc <value>               Set acceleration
  current <amps>            Set current limit
  stop                      Stop (set target=current, velocity limit=0)
  home                      Set current position as 0
  status                    Print current stepper status
  quit / exit               Exit program
"""
    )


def main():
    parser = argparse.ArgumentParser(description="Interactive Phidgets stepper controller")
    parser.add_argument("--serial", type=int, default=None, help="Phidget device serial number")
    parser.add_argument("--channel", type=int, default=0, help="Phidget channel number")
    parser.add_argument("--hub-port", type=int, default=None, help="Hub port if using VINT hub")
    parser.add_argument(
        "--hub-port-device",
        action="store_true",
        help="Set true when the channel is directly attached to a hub port",
    )
    parser.add_argument("--timeout", type=int, default=5000, help="Attach timeout in ms")
    parser.add_argument("--velocity", type=float, default=1000.0, help="Initial velocity limit")
    parser.add_argument("--acceleration", type=float, default=500.0, help="Initial acceleration")
    parser.add_argument("--current", type=float, default=1.0, help="Initial current limit (A)")

    args = parser.parse_args()

    controller = StepperController(
        serial=args.serial,
        channel=args.channel,
        hub_port=args.hub_port,
        is_hub_port_device=args.hub_port_device,
        timeout=args.timeout,
    )

    try:
        controller.connect()
        controller.configure(
            acceleration=args.acceleration,
            velocity_limit=args.velocity,
            current_limit=args.current,
        )
        controller.engage(True)

        print("Connected to stepper. Type 'help' for commands.")
        print(f"Initial status: {controller.info()}")

        while True:
            raw = input("stepper> ").strip()
            if not raw:
                continue

            parts = raw.split()
            cmd = parts[0].lower()

            if cmd in ("quit", "exit"):
                break
            elif cmd == "help":
                print_help()
            elif cmd == "engage":
                controller.engage(True)
                print("Motor engaged")
            elif cmd == "disengage":
                controller.engage(False)
                print("Motor disengaged")
            elif cmd == "move":
                if len(parts) != 2:
                    print("Usage: move <steps>")
                    continue
                target = int(parts[1])
                controller.move_to(target)
                print(f"Moving to {target}")
            elif cmd == "vel":
                if len(parts) != 2:
                    print("Usage: vel <value>")
                    continue
                v = float(parts[1])
                controller.set_velocity(v)
                print(f"Velocity limit set to {v}")
            elif cmd == "acc":
                if len(parts) != 2:
                    print("Usage: acc <value>")
                    continue
                a = float(parts[1])
                controller.stepper.setAcceleration(a)
                print(f"Acceleration set to {a}")
            elif cmd == "current":
                if len(parts) != 2:
                    print("Usage: current <amps>")
                    continue
                c = float(parts[1])
                controller.stepper.setCurrentLimit(c)
                print(f"Current limit set to {c} A")
            elif cmd == "stop":
                controller.stop()
                print("Stopped")
            elif cmd == "home":
                controller.stepper.addPositionOffset(-controller.stepper.getPosition())
                print("Current position set as 0")
            elif cmd == "status":
                print(controller.info())
            else:
                print("Unknown command. Type 'help'.")

    except PhidgetException as e:
        print(f"Phidget error ({e.code}): {e.details}", file=sys.stderr)
        sys.exit(1)
    except KeyboardInterrupt:
        print("\nInterrupted by user")
    finally:
        try:
            controller.close()
        except Exception:
            pass


if __name__ == "__main__":
    main()
