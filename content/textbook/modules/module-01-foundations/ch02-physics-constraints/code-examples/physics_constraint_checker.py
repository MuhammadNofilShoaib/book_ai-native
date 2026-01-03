#!/usr/bin/env python3
"""
Physics Constraint Checker

This example demonstrates how to implement physics constraint checking
for a mobile robot with specific physical limitations.
"""

import math
import numpy as np
from dataclasses import dataclass
from typing import Tuple, List


@dataclass
class RobotSpecifications:
    """Physical specifications of the robot"""
    mass: float = 50.0  # kg
    max_linear_velocity: float = 1.0  # m/s
    max_angular_velocity: float = 0.5  # rad/s
    max_linear_acceleration: float = 0.5  # m/s^2
    max_angular_acceleration: float = 0.2  # rad/s^2
    max_payload: float = 20.0  # kg
    wheel_radius: float = 0.1  # m
    wheelbase: float = 0.4  # m
    safety_distance: float = 0.3  # m
    robot_radius: float = 0.3  # m
    max_slope: float = 10.0  # degrees


class PhysicsConstraintChecker:
    """
    A physics constraint checker that validates robot commands
    against physical limitations.
    """

    def __init__(self, robot_specs: RobotSpecifications):
        self.specs = robot_specs
        self.current_state = {
            'linear_velocity': 0.0,
            'angular_velocity': 0.0,
            'position': (0.0, 0.0),
            'orientation': 0.0,
            'payload': 0.0,
            'timestamp': 0.0
        }

    def update_state(self, linear_vel: float, angular_vel: float,
                     position: Tuple[float, float], orientation: float,
                     payload: float, timestamp: float):
        """Update the current state of the robot"""
        self.current_state = {
            'linear_velocity': linear_vel,
            'angular_velocity': angular_vel,
            'position': position,
            'orientation': orientation,
            'payload': payload,
            'timestamp': timestamp
        }

    def check_velocity_constraints(self, desired_linear: float, desired_angular: float) -> Tuple[bool, List[str]]:
        """Check if desired velocities violate constraints"""
        violations = []

        # Check linear velocity limits
        if abs(desired_linear) > self.specs.max_linear_velocity:
            violations.append(
                f"Linear velocity limit exceeded: {desired_linear:.2f} > {self.specs.max_linear_velocity:.2f}"
            )

        # Check angular velocity limits
        if abs(desired_angular) > self.specs.max_angular_velocity:
            violations.append(
                f"Angular velocity limit exceeded: {desired_angular:.2f} > {self.specs.max_angular_velocity:.2f}"
            )

        return len(violations) == 0, violations

    def check_acceleration_constraints(self, desired_linear: float, desired_angular: float, dt: float) -> Tuple[bool, List[str]]:
        """Check if desired accelerations violate constraints"""
        if dt <= 0:
            return True, []  # Cannot calculate acceleration with zero time

        current_linear = self.current_state['linear_velocity']
        current_angular = self.current_state['angular_velocity']

        # Calculate required accelerations
        req_linear_acc = (desired_linear - current_linear) / dt
        req_angular_acc = (desired_angular - current_angular) / dt

        violations = []

        # Check linear acceleration limits
        if abs(req_linear_acc) > self.specs.max_linear_acceleration:
            violations.append(
                f"Linear acceleration limit exceeded: {req_linear_acc:.2f} > {self.specs.max_linear_acceleration:.2f}"
            )

        # Check angular acceleration limits
        if abs(req_angular_acc) > self.specs.max_angular_acceleration:
            violations.append(
                f"Angular acceleration limit exceeded: {req_angular_acc:.2f} > {self.specs.max_angular_acceleration:.2f}"
            )

        return len(violations) == 0, violations

    def check_payload_constraints(self, payload: float) -> Tuple[bool, List[str]]:
        """Check if payload exceeds limits"""
        violations = []

        if payload > self.specs.max_payload:
            violations.append(
                f"Payload limit exceeded: {payload:.2f} > {self.specs.max_payload:.2f}"
            )

        # Calculate total mass
        total_mass = self.specs.mass + payload

        # Check if acceleration is feasible with current payload
        max_traction_force = self._calculate_max_traction_force(total_mass)
        required_force_at_max_acc = total_mass * self.specs.max_linear_acceleration

        if required_force_at_max_acc > max_traction_force:
            violations.append(
                f"Cannot achieve max acceleration with payload {payload:.2f}kg: "
                f"required force {required_force_at_max_acc:.2f}N > max force {max_traction_force:.2f}N"
            )

        return len(violations) == 0, violations

    def check_slope_constraints(self, slope_angle: float) -> Tuple[bool, List[str]]:
        """Check if slope is traversable with current payload"""
        violations = []

        # Convert slope to radians
        slope_rad = math.radians(slope_angle)
        payload = self.current_state['payload']
        total_mass = self.specs.mass + payload

        # Calculate required force to overcome gravity on slope
        gravity_force = total_mass * 9.81 * math.sin(slope_rad)

        # Calculate maximum available tractive force
        max_traction_force = self._calculate_max_traction_force(total_mass)

        if gravity_force > max_traction_force * 0.8:  # Use 80% of available force for safety
            violations.append(
                f"Slope too steep for current payload: "
                f"slope {slope_angle:.1f}° requires {gravity_force:.2f}N, "
                f"max available {max_traction_force * 0.8:.2f}N"
            )

        return len(violations) == 0, violations

    def check_navigation_constraints(self, obstacles: List[Tuple[float, float]],
                                   target: Tuple[float, float]) -> Tuple[bool, List[str]]:
        """Check navigation constraints for obstacles and path"""
        violations = []

        # Check for collision risk
        robot_pos = self.current_state['position']

        for obs_x, obs_y in obstacles:
            distance = math.sqrt((robot_pos[0] - obs_x)**2 + (robot_pos[1] - obs_y)**2)
            min_safe_distance = self.specs.safety_distance + self.specs.robot_radius

            if distance < min_safe_distance:
                violations.append(
                    f"Collision risk: obstacle at ({obs_x:.2f}, {obs_y:.2f}) is "
                    f"{distance:.2f}m away, minimum safe distance is {min_safe_distance:.2f}m"
                )

        # Check if target is reachable considering dynamics
        dx = target[0] - robot_pos[0]
        dy = target[1] - robot_pos[1]
        distance_to_target = math.sqrt(dx**2 + dy**2)

        # Estimate minimum stopping distance
        current_speed = abs(self.current_state['linear_velocity'])
        min_stopping_dist = self._calculate_min_stopping_distance(current_speed)

        if distance_to_target < min_stopping_dist:
            violations.append(
                f"Target too close for safe stopping: "
                f"distance {distance_to_target:.2f}m, min stopping {min_stopping_dist:.2f}m"
            )

        return len(violations) == 0, violations

    def _calculate_max_traction_force(self, total_mass: float) -> float:
        """Calculate maximum tractive force based on robot specifications"""
        # Simplified calculation - in reality this would depend on motor specifications
        # and wheel-ground interaction
        return total_mass * self.specs.max_linear_acceleration * 2.0  # Safety factor

    def _calculate_min_stopping_distance(self, current_speed: float) -> float:
        """Calculate minimum distance needed to stop from current speed"""
        if current_speed <= 0:
            return 0.0

        # Use kinematic equation: v² = u² + 2as (where v = 0, u = current_speed, a = -max_deceleration)
        # Solving for s: s = u² / (2a)
        stopping_distance = (current_speed ** 2) / (2 * self.specs.max_linear_acceleration)

        # Add safety margin
        return stopping_distance * 1.5  # 50% safety margin

    def validate_command(self, desired_linear: float, desired_angular: float,
                        dt: float, payload: float, slope: float,
                        obstacles: List[Tuple[float, float]],
                        target: Tuple[float, float]) -> Tuple[bool, List[str]]:
        """
        Validate a complete robot command against all physics constraints
        """
        all_violations = []

        # Check velocity constraints
        valid, violations = self.check_velocity_constraints(desired_linear, desired_angular)
        if not valid:
            all_violations.extend(violations)

        # Check acceleration constraints
        valid, violations = self.check_acceleration_constraints(desired_linear, desired_angular, dt)
        if not valid:
            all_violations.extend(violations)

        # Check payload constraints
        valid, violations = self.check_payload_constraints(payload)
        if not valid:
            all_violations.extend(violations)

        # Check slope constraints
        valid, violations = self.check_slope_constraints(slope)
        if not valid:
            all_violations.extend(violations)

        # Check navigation constraints
        valid, violations = self.check_navigation_constraints(obstacles, target)
        if not valid:
            all_violations.extend(violations)

        return len(all_violations) == 0, all_violations


def demonstrate_physics_constraints():
    """Demonstrate the physics constraint checking system"""
    print("=== Physics Constraint Checker Demo ===\n")

    # Create robot specifications
    robot_specs = RobotSpecifications(
        mass=50.0,  # kg
        max_linear_velocity=1.0,  # m/s
        max_angular_velocity=0.5,  # rad/s
        max_linear_acceleration=0.5,  # m/s^2
        max_angular_acceleration=0.2,  # rad/s^2
        max_payload=20.0  # kg
    )

    # Create constraint checker
    checker = PhysicsConstraintChecker(robot_specs)

    print("1. Basic Velocity Constraint Check:")
    print("   - Max linear velocity: 1.0 m/s")
    print("   - Max angular velocity: 0.5 rad/s")

    # Test velocity constraints
    valid, violations = checker.check_velocity_constraints(1.2, 0.3)
    print(f"   - Command (1.2, 0.3): {'VALID' if valid else 'INVALID'}")
    for v in violations:
        print(f"     Violation: {v}")

    valid, violations = checker.check_velocity_constraints(0.8, 0.4)
    print(f"   - Command (0.8, 0.4): {'VALID' if valid else 'INVALID'}")
    for v in violations:
        print(f"     Violation: {v}")
    print()

    print("2. Acceleration Constraint Check:")
    print("   - Max linear acceleration: 0.5 m/s²")
    print("   - Max angular acceleration: 0.2 rad/s²")

    # Update state to simulate current motion
    checker.update_state(linear_vel=0.5, angular_vel=0.1,
                        position=(0.0, 0.0), orientation=0.0,
                        payload=5.0, timestamp=0.0)

    # Test acceleration constraints (dt = 0.1s)
    valid, violations = checker.check_acceleration_constraints(0.8, 0.2, 0.1)
    print(f"   - From (0.5, 0.1) to (0.8, 0.2) in 0.1s: {'VALID' if valid else 'INVALID'}")
    for v in violations:
        print(f"     Violation: {v}")
    print()

    print("3. Complete Command Validation:")
    print("   Testing a complete navigation command with all constraints")

    # Define obstacles and target
    obstacles = [(2.0, 1.0), (3.0, 0.5), (1.5, 2.0)]
    target = (5.0, 5.0)

    # Test a command that should violate multiple constraints
    valid, violations = checker.validate_command(
        desired_linear=1.5,  # Too fast
        desired_angular=0.6,  # Too fast
        dt=0.1,
        payload=25.0,  # Too much payload
        slope=15.0,  # Too steep
        obstacles=obstacles,
        target=target
    )

    print(f"   - Complete command validation: {'VALID' if valid else 'INVALID'}")
    for v in violations:
        print(f"     Violation: {v}")
    print()

    print("4. Valid Command Example:")
    # Test a command that should be valid
    valid, violations = checker.validate_command(
        desired_linear=0.8,  # Within limits
        desired_angular=0.3,  # Within limits
        dt=0.1,
        payload=10.0,  # Within limits
        slope=5.0,  # Within limits
        obstacles=[(5.0, 5.0)],  # Far obstacles
        target=(1.0, 1.0)
    )

    print(f"   - Complete command validation: {'VALID' if valid else 'INVALID'}")
    if violations:
        for v in violations:
            print(f"     Violation: {v}")
    else:
        print("     No violations - command is valid!")
    print()

    print("5. Physics-Aware Navigation:")
    print("   Demonstrating how physics constraints affect navigation decisions")

    # Simulate approaching an obstacle
    checker.update_state(linear_vel=0.8, angular_vel=0.0,
                        position=(0.0, 0.0), orientation=0.0,
                        payload=10.0, timestamp=0.0)

    # Check navigation to target with nearby obstacles
    obstacles_close = [(0.5, 0.0), (0.8, 0.1)]  # Very close obstacles
    target = (2.0, 0.0)

    valid, violations = checker.check_navigation_constraints(obstacles_close, target)
    print(f"   - Navigation with close obstacles: {'VALID' if valid else 'INVALID'}")
    for v in violations:
        print(f"     Violation: {v}")
    print()

    print("This demonstration shows how physics constraints")
    print("must be checked at multiple levels for safe robot operation.")


if __name__ == "__main__":
    demonstrate_physics_constraints()