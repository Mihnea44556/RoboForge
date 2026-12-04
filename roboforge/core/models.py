from dataclasses import dataclass


@dataclass
class RobotConfig:
    name: str = "Scout-01"
    wheels: bool = True
    battery: bool = True
    front_sensor: bool = True
    motor_power: float = 1.0
