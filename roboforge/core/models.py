from dataclasses import dataclass
from math import isfinite

@dataclass
class RobotConfig:
    name: str = "Scout-01"
    wheels: bool = False
    battery: bool = False
    front_sensor: bool = False
    motor_power: float = 1.0
    gripper: bool = False

    def __post_init__(self) -> None:
        if not isfinite(self.motor_power):
            raise ValueError("motor power must be finite")
        if self.motor_power < 0.5 or self.motor_power > 1.5:
            raise ValueError("motor power must be between 0.5 and 1.5")