# Practical Example

## Physics-Constrained Mobile Robot Navigation

### Scenario: Mobile Robot Navigation with Physics Constraints

This example demonstrates how physics constraints affect mobile robot navigation. We'll implement a simple robot that must navigate while respecting physical limitations such as maximum acceleration, velocity limits, and collision avoidance.

### Complete Implementation

#### 1. Physics-Constrained Robot Controller
```python
#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist, PoseStamped, Point
from sensor_msgs.msg import LaserScan
from nav_msgs.msg import Odometry
from visualization_msgs.msg import Marker
import math
import numpy as np

class PhysicsConstrainedRobot(Node):
    def __init__(self):
        super().__init__('physics_constrained_robot')

        # Publishers and subscribers
        self.cmd_vel_publisher = self.create_publisher(Twist, 'cmd_vel', 10)
        self.scan_subscriber = self.create_subscription(LaserScan, 'scan', self.scan_callback, 10)
        self.odom_subscriber = self.create_subscription(Odometry, 'odom', self.odom_callback, 10)
        self.path_publisher = self.create_publisher(PoseStamped, 'current_goal', 10)
        self.marker_publisher = self.create_publisher(Marker, 'robot_marker', 10)

        # Physics constraints
        self.max_linear_velocity = 0.5  # m/s
        self.max_angular_velocity = 0.8  # rad/s
        self.max_linear_acceleration = 0.5  # m/s^2
        self.max_angular_acceleration = 1.0  # rad/s^2
        self.safety_distance = 0.5  # meters
        self.robot_radius = 0.3  # meters

        # Robot state
        self.current_pose = None
        self.current_twist = None
        self.scan_data = None
        self.target_position = None
        self.current_cmd = Twist()
        self.last_time = self.get_clock().now()

        # Timer for control loop
        self.control_timer = self.create_timer(0.05, self.control_loop)  # 20Hz

        # Set initial target
        self.set_target(3.0, 3.0)  # Navigate to (3,3)

    def scan_callback(self, msg):
        """Process laser scan data"""
        self.scan_data = msg

    def odom_callback(self, msg):
        """Process odometry data"""
        self.current_pose = msg.pose.pose
        self.current_twist = msg.twist.twist

    def set_target(self, x, y):
        """Set navigation target"""
        self.target_position = [x, y]
        goal_msg = PoseStamped()
        goal_msg.header.stamp = self.get_clock().now().to_msg()
        goal_msg.header.frame_id = "map"
        goal_msg.pose.position.x = x
        goal_msg.pose.position.y = y
        self.path_publisher.publish(goal_msg)

    def get_distance_to_target(self):
        """Calculate distance to target"""
        if self.current_pose and self.target_position:
            dx = self.target_position[0] - self.current_pose.position.x
            dy = self.target_position[1] - self.current_pose.position.y
            return math.sqrt(dx*dx + dy*dy)
        return float('inf')

    def get_angle_to_target(self):
        """Calculate angle to target"""
        if self.current_pose and self.target_position:
            dx = self.target_position[0] - self.current_pose.position.x
            dy = self.target_position[1] - self.current_pose.position.y
            target_angle = math.atan2(dy, dx)
            current_yaw = self.get_yaw_from_quaternion(self.current_pose.orientation)
            return self.normalize_angle(target_angle - current_yaw)
        return 0.0

    def get_yaw_from_quaternion(self, q):
        """Extract yaw from quaternion"""
        siny_cosp = 2 * (q.w * q.z + q.x * q.y)
        cosy_cosp = 1 - 2 * (q.y * q.y + q.z * q.z)
        return math.atan2(siny_cosp, cosy_cosp)

    def normalize_angle(self, angle):
        """Normalize angle to [-pi, pi]"""
        while angle > math.pi:
            angle -= 2 * math.pi
        while angle < -math.pi:
            angle += 2 * math.pi
        return angle

    def check_collision_risk(self):
        """Check for collision risk based on laser scan"""
        if not self.scan_data:
            return False

        # Check for obstacles in front of robot
        front_range = len(self.scan_data.ranges) // 2
        scan_window = 30  # Check 30 rays around front

        for i in range(max(0, front_range - scan_window), min(len(self.scan_data.ranges), front_range + scan_window)):
            if not math.isnan(self.scan_data.ranges[i]) and self.scan_data.ranges[i] < self.safety_distance + self.robot_radius:
                return True

        return False

    def apply_physics_constraints(self, desired_cmd):
        """Apply physics constraints to desired command"""
        constrained_cmd = Twist()

        # Get current time for acceleration calculations
        current_time = self.get_clock().now()
        dt = (current_time - self.last_time).nanoseconds / 1e9
        self.last_time = current_time

        if dt > 0:
            # Apply acceleration limits
            linear_diff = desired_cmd.linear.x - self.current_cmd.linear.x
            angular_diff = desired_cmd.angular.z - self.current_cmd.angular.z

            max_linear_change = self.max_linear_acceleration * dt
            max_angular_change = self.max_angular_acceleration * dt

            linear_change = max(min(linear_diff, max_linear_change), -max_linear_change)
            angular_change = max(min(angular_diff, max_angular_change), -max_angular_change)

            # Apply velocity limits
            constrained_cmd.linear.x = max(min(self.current_cmd.linear.x + linear_change,
                                            self.max_linear_velocity),
                                         -self.max_linear_velocity)

            constrained_cmd.angular.z = max(min(self.current_cmd.angular.z + angular_change,
                                             self.max_angular_velocity),
                                          -self.max_angular_velocity)
        else:
            # Apply velocity limits directly if dt is zero
            constrained_cmd.linear.x = max(min(desired_cmd.linear.x, self.max_linear_velocity),
                                         -self.max_linear_velocity)
            constrained_cmd.angular.z = max(min(desired_cmd.angular.z, self.max_angular_velocity),
                                          -self.max_angular_velocity)

        return constrained_cmd

    def control_loop(self):
        """Main control loop with physics constraints"""
        if not self.current_pose or not self.target_position:
            return

        # Check for collision risk
        if self.check_collision_risk():
            # Emergency stop if collision imminent
            emergency_cmd = Twist()
            self.current_cmd = emergency_cmd
            self.cmd_vel_publisher.publish(emergency_cmd)
            self.get_logger().warn("Collision risk detected! Emergency stop activated.")
            return

        # Calculate desired motion
        distance_to_target = self.get_distance_to_target()
        angle_to_target = self.get_angle_to_target()

        desired_cmd = Twist()

        # Navigation logic
        if distance_to_target > 0.2:  # Not at target
            # Proportional control for angle
            desired_cmd.angular.z = max(min(angle_to_target * 1.0, self.max_angular_velocity),
                                      -self.max_angular_velocity)

            # Move forward if roughly aligned with target
            if abs(angle_to_target) < 0.5:  # Within 30 degrees
                desired_cmd.linear.x = max(min(distance_to_target * 0.5, self.max_linear_velocity),
                                         0.1)  # Minimum speed to prevent stopping
        else:
            # At target, stop
            desired_cmd.linear.x = 0.0
            desired_cmd.angular.z = 0.0

        # Apply physics constraints
        self.current_cmd = self.apply_physics_constraints(desired_cmd)

        # Publish command
        self.cmd_vel_publisher.publish(self.current_cmd)

        # Log status
        self.get_logger().info(f"Distance to target: {distance_to_target:.2f}, "
                              f"Linear: {self.current_cmd.linear.x:.2f}, "
                              f"Angular: {self.current_cmd.angular.z:.2f}")

        # Publish visualization marker
        self.publish_marker()

    def publish_marker(self):
        """Publish visualization marker for Rviz"""
        marker = Marker()
        marker.header.frame_id = "map"
        marker.header.stamp = self.get_clock().now().to_msg()
        marker.ns = "physics_constraints"
        marker.id = 0
        marker.type = Marker.SPHERE
        marker.action = Marker.ADD

        if self.current_pose:
            marker.pose.position = self.current_pose.position
            marker.pose.orientation = self.current_pose.orientation

        marker.scale.x = 0.6  # Robot size
        marker.scale.y = 0.6
        marker.scale.z = 0.2

        marker.color.r = 1.0
        marker.color.g = 0.0
        marker.color.b = 0.0
        marker.color.a = 0.8

        self.marker_publisher.publish(marker)

def main(args=None):
    rclpy.init(args=args)
    robot = PhysicsConstrainedRobot()

    try:
        rclpy.spin(robot)
    except KeyboardInterrupt:
        pass
    finally:
        # Stop robot before shutting down
        stop_cmd = Twist()
        robot.cmd_vel_publisher.publish(stop_cmd)
        robot.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
```

#### 2. Physics Constraint Validator Node
```python
#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from sensor_msgs.msg import JointState, LaserScan
from std_msgs.msg import Bool
from visualization_msgs.msg import Marker
import math

class PhysicsConstraintValidator(Node):
    def __init__(self):
        super().__init__('physics_constraint_validator')

        # Subscribers
        self.cmd_subscriber = self.create_subscription(Twist, 'cmd_vel_raw', self.cmd_callback, 10)
        self.joint_subscriber = self.create_subscription(JointState, 'joint_states', self.joint_callback, 10)
        self.scan_subscriber = self.create_subscription(LaserScan, 'scan', self.scan_callback, 10)

        # Publishers
        self.safe_cmd_publisher = self.create_publisher(Twist, 'cmd_vel', 10)
        self.safety_status_publisher = self.create_publisher(Bool, 'safety_status', 10)
        self.violation_marker_publisher = self.create_publisher(Marker, 'constraint_violation_marker', 10)

        # Physics constraints
        self.constraints = {
            'max_linear_velocity': 0.8,      # m/s
            'max_angular_velocity': 1.0,     # rad/s
            'max_linear_acceleration': 1.0,  # m/s^2
            'max_angular_acceleration': 2.0, # rad/s^2
            'min_safety_distance': 0.3,      # meters
            'robot_radius': 0.3,             # meters
        }

        # State tracking
        self.last_cmd = Twist()
        self.last_time = self.get_clock().now()
        self.scan_data = None
        self.is_safe = True

    def cmd_callback(self, msg):
        """Process incoming commands and apply constraints"""
        current_time = self.get_clock().now()
        dt = (current_time - self.last_time).nanoseconds / 1e9
        self.last_time = current_time

        # Apply velocity constraints
        constrained_cmd = Twist()
        constrained_cmd.linear.x = max(min(msg.linear.x, self.constraints['max_linear_velocity']),
                                     -self.constraints['max_linear_velocity'])
        constrained_cmd.angular.z = max(min(msg.angular.z, self.constraints['max_angular_velocity']),
                                      -self.constraints['max_angular_velocity'])

        # Apply acceleration constraints if dt > 0
        if dt > 0:
            linear_diff = constrained_cmd.linear.x - self.last_cmd.linear.x
            angular_diff = constrained_cmd.angular.z - self.last_cmd.angular.z

            max_linear_change = self.constraints['max_linear_acceleration'] * dt
            max_angular_change = self.constraints['max_angular_acceleration'] * dt

            linear_change = max(min(linear_diff, max_linear_change), -max_linear_change)
            angular_change = max(min(angular_diff, max_angular_change), -max_angular_change)

            constrained_cmd.linear.x = self.last_cmd.linear.x + linear_change
            constrained_cmd.angular.z = self.last_cmd.angular.z + angular_change

        # Check safety distance if scan data is available
        if self.scan_data and self.check_safety_violation():
            # Emergency stop if safety constraint violated
            constrained_cmd.linear.x = 0.0
            constrained_cmd.angular.z = 0.0
            self.is_safe = False
            self.get_logger().error("SAFETY CONSTRAINT VIOLATION: Emergency stop!")
            self.publish_violation_marker()
        else:
            self.is_safe = True

        # Update last command
        self.last_cmd = constrained_cmd

        # Publish constrained command and safety status
        self.safe_cmd_publisher.publish(constrained_cmd)

        safety_msg = Bool()
        safety_msg.data = self.is_safe
        self.safety_status_publisher.publish(safety_msg)

    def joint_callback(self, msg):
        """Process joint states if needed for constraint validation"""
        pass  # Not used in this example but could validate joint constraints

    def scan_callback(self, msg):
        """Update laser scan data"""
        self.scan_data = msg

    def check_safety_violation(self):
        """Check if movement would violate safety constraints"""
        if not self.scan_data:
            return False

        # Check if current command would cause collision
        if self.last_cmd.linear.x > 0:  # Moving forward
            # Check front sector of scan
            front_idx = len(self.scan_data.ranges) // 2
            safety_range = int(0.5 * len(self.scan_data.ranges) / 6)  # 30-degree sector

            for i in range(max(0, front_idx - safety_range), min(len(self.scan_data.ranges), front_idx + safety_range)):
                if (not math.isnan(self.scan_data.ranges[i]) and
                    self.scan_data.ranges[i] < self.constraints['min_safety_distance'] + self.constraints['robot_radius']):
                    return True

        return False

    def publish_violation_marker(self):
        """Publish visualization marker for constraint violation"""
        marker = Marker()
        marker.header.frame_id = "map"
        marker.header.stamp = self.get_clock().now().to_msg()
        marker.ns = "constraint_violations"
        marker.id = 0
        marker.type = Marker.TEXT_VIEW_FACING
        marker.action = Marker.ADD

        marker.pose.position.z = 1.0  # Above robot
        marker.text = "CONSTRAINT VIOLATION!"
        marker.scale.z = 0.3  # Text height
        marker.color.r = 1.0
        marker.color.g = 0.0
        marker.color.b = 0.0
        marker.color.a = 1.0

        self.violation_marker_publisher.publish(marker)

def main(args=None):
    rclpy.init(args=args)
    validator = PhysicsConstraintValidator()

    try:
        rclpy.spin(validator)
    except KeyboardInterrupt:
        pass
    finally:
        validator.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
```

#### 3. Launch File
```xml
<launch>
  <!-- Physics-constrained robot controller -->
  <node pkg="your_package" exec="physics_constrained_robot" name="physics_robot_controller">
    <param name="max_linear_velocity" value="0.5"/>
    <param name="max_angular_velocity" value="0.8"/>
    <param name="safety_distance" value="0.5"/>
  </node>

  <!-- Physics constraint validator -->
  <node pkg="your_package" exec="physics_constraint_validator" name="constraint_validator">
    <param name="max_linear_velocity" value="0.8"/>
    <param name="min_safety_distance" value="0.3"/>
  </node>

  <!-- Robot simulator or actual robot interface -->
  <node pkg="gazebo_ros" exec="spawn_entity.py" name="robot_spawner"
        args="-entity turtlebot3 -file $(find-pkg-share your_robot_description)/urdf/robot.urdf.xacro"/>
</launch>
```

### Running the Example

To run this physics-constrained navigation example:

1. **Start the robot simulation:**
```bash
# Launch the simulation environment
ros2 launch your_package physics_navigation.launch.py
```

2. **Monitor the robot's behavior:**
```bash
# View robot status
ros2 topic echo /cmd_vel

# Monitor safety status
ros2 topic echo /safety_status

# Visualize in Rviz
ros2 run rviz2 rviz2
```

### Key Physics Constraints Demonstrated

1. **Velocity Limits**: The robot cannot exceed maximum linear and angular velocities
2. **Acceleration Limits**: The robot's acceleration is limited, preventing sudden changes in motion
3. **Safety Constraints**: Collision avoidance based on sensor data
4. **Real-time Response**: The system responds to changing conditions within physics constraints

### Results and Analysis

This practical example demonstrates how physics constraints fundamentally change robot behavior:

- **Without Constraints**: Robot could potentially move faster but risk collisions or instability
- **With Constraints**: Robot moves more cautiously but safely, respecting physical limitations
- **Real-time Adaptation**: The system continuously adjusts to environmental conditions while maintaining safety

The example shows how physics constraints are not just limitations but essential requirements for safe and effective robot operation in real-world environments.