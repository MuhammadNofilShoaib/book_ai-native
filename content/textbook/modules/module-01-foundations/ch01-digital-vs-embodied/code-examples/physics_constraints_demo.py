#!/usr/bin/env python3
"""
Physics Constraints Demonstration

This example demonstrates the fundamental differences between digital AI and
embodied intelligence by showing how physics constraints affect a system.

Digital AI: Can process information without considering physical laws
Embodied Intelligence: Must operate within physical constraints
"""

import math
import time
from dataclasses import dataclass
from typing import Tuple


@dataclass
class RobotState:
    """Represents the state of a physical robot"""
    x: float = 0.0  # position (m)
    y: float = 0.0
    theta: float = 0.0  # orientation (radians)
    v: float = 0.0  # linear velocity (m/s)
    omega: float = 0.0  # angular velocity (rad/s)
    max_velocity: float = 1.0  # max linear velocity (m/s)
    max_angular_velocity: float = 1.0  # max angular velocity (rad/s)
    max_acceleration: float = 0.5  # max acceleration (m/s^2)
    max_angular_acceleration: float = 0.5  # max angular acceleration (rad/s^2)


class DigitalAISystem:
    """
    A digital AI system that processes information without physical constraints.
    It can instantly calculate trajectories and positions without considering physics.
    """

    def calculate_optimal_path(self, start: Tuple[float, float], goal: Tuple[float, float]):
        """
        In digital AI, we can calculate optimal paths instantly without
        considering physical constraints like acceleration limits.
        """
        dx = goal[0] - start[0]
        dy = goal[1] - start[1]

        # In digital AI, we can instantly know the optimal path
        distance = math.sqrt(dx**2 + dy**2)
        angle = math.atan2(dy, dx)

        # We can calculate this path instantly without considering:
        # - Acceleration limits
        # - Momentum
        # - Friction
        # - Physical wear
        return {
            'distance': distance,
            'angle': angle,
            'straight_line': True,
            'time_to_goal': distance / 1.0  # Assuming constant velocity
        }


class EmbodiedIntelligenceSystem:
    """
    An embodied intelligence system that must consider physical constraints
    when planning and executing actions.
    """

    def __init__(self):
        self.state = RobotState()
        self.dt = 0.1  # time step (s)

    def update_dynamics(self, desired_v: float, desired_omega: float):
        """
        Update robot state considering physical constraints like:
        - Acceleration limits
        - Momentum
        - Real-time processing
        """
        # Apply acceleration limits (physics constraint)
        dv = max(min(desired_v - self.state.v,
                    self.state.max_acceleration * self.dt),
                 -self.state.max_acceleration * self.dt)
        domega = max(min(desired_omega - self.state.omega,
                        self.state.max_angular_acceleration * self.dt),
                     -self.state.max_angular_acceleration * self.dt)

        # Update velocities with constraints
        new_v = max(min(self.state.v + dv, self.state.max_velocity),
                   -self.state.max_velocity)
        new_omega = max(min(self.state.omega + domega, self.state.max_angular_velocity),
                       -self.state.max_angular_velocity)

        # Update state based on kinematic equations (physics)
        self.state.x += new_v * math.cos(self.state.theta) * self.dt
        self.state.y += new_v * math.sin(self.state.theta) * self.dt
        self.state.theta += new_omega * self.dt
        self.state.v = new_v
        self.state.omega = new_omega

    def navigate_to_goal(self, goal: Tuple[float, float], max_time: float = 10.0):
        """
        Navigate to goal considering physical constraints.
        This takes real time and cannot be calculated instantly.
        """
        start_time = time.time()
        path = []

        while time.time() - start_time < max_time:
            # Calculate desired direction to goal
            dx = goal[0] - self.state.x
            dy = goal[1] - self.state.y
            distance_to_goal = math.sqrt(dx**2 + dy**2)

            # Store current position in path
            path.append((self.state.x, self.state.y))

            # If close enough to goal, stop
            if distance_to_goal < 0.1:  # 10cm tolerance
                break

            # Calculate desired velocities (considering physics constraints)
            desired_v = min(distance_to_goal, self.state.max_velocity)
            desired_theta = math.atan2(dy, dx)
            theta_error = desired_theta - self.state.theta

            # Normalize angle error
            while theta_error > math.pi:
                theta_error -= 2 * math.pi
            while theta_error < -math.pi:
                theta_error += 2 * math.pi

            desired_omega = max(min(theta_error * 2, self.state.max_angular_velocity),
                               -self.state.max_angular_velocity)

            # Update robot state considering physics
            self.update_dynamics(desired_v, desired_omega)

            # This represents real-time execution (cannot be done instantly)
            time.sleep(self.dt)

        return {
            'path': path,
            'final_position': (self.state.x, self.state.y),
            'time_elapsed': time.time() - start_time,
            'distance_to_goal': math.sqrt((goal[0] - self.state.x)**2 +
                                        (goal[1] - self.state.y)**2)
        }


def demonstrate_differences():
    """
    Demonstrate the key differences between digital AI and embodied intelligence
    """
    print("=== Digital AI vs. Embodied Intelligence ===\n")

    # Define a goal
    goal = (5.0, 3.0)  # 5m east, 3m north

    print("1. Digital AI Approach:")
    print("   - Can instantly calculate optimal path")
    print("   - No physical constraints to consider")
    print("   - Can process multiple scenarios simultaneously")

    digital_ai = DigitalAISystem()
    digital_result = digital_ai.calculate_optimal_path((0, 0), goal)

    print(f"   - Optimal distance: {digital_result['distance']:.2f}m")
    print(f"   - Required angle: {math.degrees(digital_result['angle']):.2f}°")
    print(f"   - Time to calculate: < 0.001s (instantaneous)")
    print()

    print("2. Embodied Intelligence Approach:")
    print("   - Must consider physical constraints (acceleration, momentum)")
    print("   - Requires real-time execution")
    print("   - Affected by sensor noise, actuator limitations")

    embodied_system = EmbodiedIntelligenceSystem()

    print("   - Starting navigation (this will take real time)...")
    start_time = time.time()
    embodied_result = embodied_system.navigate_to_goal(goal)
    actual_time = time.time() - start_time

    print(f"   - Actual time elapsed: {embodied_result['time_elapsed']:.2f}s")
    print(f"   - Final position: ({embodied_result['final_position'][0]:.2f}, {embodied_result['final_position'][1]:.2f})")
    print(f"   - Distance to goal: {embodied_result['distance_to_goal']:.2f}m")
    print(f"   - Path length: {len(embodied_result['path']) * 0.1:.2f}s of movement")
    print()

    print("3. Key Differences:")
    print("   - Digital AI: Instantaneous calculation, no physical constraints")
    print("   - Embodied Intelligence: Real-time execution, physics-limited")
    print("   - Digital AI: Perfect information, deterministic results")
    print("   - Embodied Intelligence: Sensor noise, uncertainty, safety considerations")
    print("   - Digital AI: Can process hypothetical scenarios instantly")
    print("   - Embodied Intelligence: Must operate within physical reality")


if __name__ == "__main__":
    demonstrate_differences()