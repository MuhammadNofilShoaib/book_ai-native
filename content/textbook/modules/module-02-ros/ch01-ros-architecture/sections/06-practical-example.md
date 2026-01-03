# Practical Example

## Implementing a Mobile Robot Navigation System with ROS 2

### Scenario: Autonomous Mobile Robot for Warehouse Navigation

This example demonstrates a complete ROS 2-based mobile robot navigation system that incorporates multiple architectural concepts including nodes, topics, services, actions, parameters, and transforms. The robot must navigate through a warehouse environment while avoiding obstacles and reaching specified destinations.

### Complete System Implementation

#### 1. Robot Controller Node
```python
#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist, PoseStamped
from sensor_msgs.msg import LaserScan
from nav_msgs.msg import Odometry
from std_msgs.msg import Bool
from rclpy.qos import QoSProfile, ReliabilityPolicy, DurabilityPolicy
import math
import numpy as np

class RobotControllerNode(Node):
    def __init__(self):
        super().__init__('robot_controller')

        # QoS profiles
        reliable_qos = QoSProfile(
            depth=10,
            reliability=ReliabilityPolicy.RELIABLE,
            durability=DurabilityPolicy.VOLATILE
        )

        best_effort_qos = QoSProfile(
            depth=1,
            reliability=ReliabilityPolicy.BEST_EFFORT,
            durability=DurabilityPolicy.VOLATILE
        )

        # Publishers
        self.cmd_vel_pub = self.create_publisher(Twist, 'cmd_vel', reliable_qos)
        self.status_pub = self.create_publisher(Bool, 'robot_status', reliable_qos)

        # Subscribers
        self.scan_sub = self.create_subscription(
            LaserScan, 'scan', self.scan_callback, best_effort_qos)
        self.odom_sub = self.create_subscription(
            Odometry, 'odom', self.odom_callback, reliable_qos)

        # Parameters
        self.declare_parameter('max_linear_velocity', 0.5)
        self.declare_parameter('max_angular_velocity', 0.8)
        self.declare_parameter('safety_distance', 0.5)
        self.declare_parameter('robot_radius', 0.3)

        # Robot state
        self.scan_data = None
        self.odom_data = None
        self.current_pose = None
        self.current_twist = None
        self.target_pose = None
        self.is_navigating = False
        self.emergency_stop = False

        # Control parameters
        self.max_linear_vel = self.get_parameter('max_linear_velocity').value
        self.max_angular_vel = self.get_parameter('max_angular_velocity').value
        self.safety_distance = self.get_parameter('safety_distance').value
        self.robot_radius = self.get_parameter('robot_radius').value

        # Control timer
        self.control_timer = self.create_timer(0.1, self.control_loop)  # 10Hz

        self.get_logger().info('Robot Controller Node Initialized')

    def scan_callback(self, msg):
        """Process laser scan data"""
        self.scan_data = msg

    def odom_callback(self, msg):
        """Process odometry data"""
        self.odom_data = msg
        self.current_pose = msg.pose.pose
        self.current_twist = msg.twist.twist

    def set_target(self, x, y):
        """Set navigation target"""
        self.target_pose = (x, y)
        self.is_navigating = True
        self.get_logger().info(f'Setting target to: ({x}, {y})')

    def get_yaw_from_quaternion(self, q):
        """Extract yaw from quaternion"""
        siny_cosp = 2 * (q.w * q.z + q.x * q.y)
        cosy_cosp = 1 - 2 * (q.y * q.y + q.z * q.z)
        return math.atan2(siny_cosp, cosy_cosp)

    def check_collision_risk(self):
        """Check for collision risk based on laser scan"""
        if not self.scan_data:
            return False

        # Check front sector for obstacles
        front_idx = len(self.scan_data.ranges) // 2
        scan_window = 30  # Check 30 rays around front

        for i in range(max(0, front_idx - scan_window), min(len(self.scan_data.ranges), front_idx + scan_window)):
            if not math.isnan(self.scan_data.ranges[i]) and self.scan_data.ranges[i] < self.safety_distance + self.robot_radius:
                return True

        return False

    def control_loop(self):
        """Main control loop"""
        if self.emergency_stop:
            # Emergency stop - send zero velocity
            cmd = Twist()
            self.cmd_vel_pub.publish(cmd)
            return

        if not self.current_pose or not self.target_pose:
            return

        # Check for collision risk
        if self.check_collision_risk():
            self.emergency_stop = True
            cmd = Twist()
            self.cmd_vel_pub.publish(cmd)
            self.get_logger().warn('Collision risk detected! Emergency stop activated.')
            return

        # Calculate navigation commands
        cmd = Twist()

        # Get current position and orientation
        current_x = self.current_pose.position.x
        current_y = self.current_pose.position.y
        current_yaw = self.get_yaw_from_quaternion(self.current_pose.orientation)

        # Calculate target vector
        target_x, target_y = self.target_pose
        dx = target_x - current_x
        dy = target_y - current_y
        distance_to_target = math.sqrt(dx*dx + dy*dy)

        # Calculate target angle
        target_angle = math.atan2(dy, dx)
        angle_error = target_angle - current_yaw

        # Normalize angle error to [-π, π]
        while angle_error > math.pi:
            angle_error -= 2 * math.pi
        while angle_error < -math.pi:
            angle_error += 2 * math.pi

        # Navigation logic
        if distance_to_target > 0.2:  # Not at target
            # Rotate towards target if not aligned
            if abs(angle_error) > 0.1:  # 5.7 degrees threshold
                cmd.angular.z = max(min(angle_error * 1.5, self.max_angular_vel), -self.max_angular_vel)
            else:
                # Move forward toward target
                cmd.linear.x = max(min(distance_to_target * 0.5, self.max_linear_vel), 0.1)
        else:
            # Reached target
            cmd.linear.x = 0.0
            cmd.angular.z = 0.0
            if self.is_navigating:
                self.get_logger().info(f'Reached target: ({target_x}, {target_y})')
                self.is_navigating = False

        # Publish command
        self.cmd_vel_pub.publish(cmd)

        # Publish status
        status_msg = Bool()
        status_msg.data = not self.emergency_stop
        self.status_pub.publish(status_msg)

        # Log status
        self.get_logger().info(
            f'Pos:({current_x:.2f},{current_y:.2f}) '
            f'Dist:{distance_to_target:.2f} '
            f'Lin:{cmd.linear.x:.2f} '
            f'Ang:{cmd.angular.z:.2f}'
        )

def main(args=None):
    rclpy.init(args=args)
    node = RobotControllerNode()

    # Set a target for demonstration
    node.set_target(3.0, 3.0)

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        node.get_logger().info('Shutting down robot controller...')
    finally:
        # Send stop command before shutdown
        stop_cmd = Twist()
        node.cmd_vel_pub.publish(stop_cmd)
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
```

#### 2. Navigation Manager Node
```python
#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import PoseStamped, Point
from std_msgs.msg import String, Bool
from sensor_msgs.msg import LaserScan
from std_msgs.msg import Header
import math
from collections import deque

class NavigationManagerNode(Node):
    def __init__(self):
        super().__init__('navigation_manager')

        # Publishers
        self.nav_goal_pub = self.create_publisher(PoseStamped, 'nav_goal', 10)
        self.path_pub = self.create_publisher(String, 'current_path', 10)
        self.emergency_stop_pub = self.create_publisher(Bool, 'emergency_stop_request', 10)

        # Subscribers
        self.scan_sub = self.create_subscription(LaserScan, 'scan', self.scan_callback, 10)
        self.status_sub = self.create_subscription(Bool, 'robot_status', self.status_callback, 10)

        # Parameters
        self.declare_parameter('waypoint_queue_size', 10)
        self.declare_parameter('navigation_timeout', 30.0)  # seconds

        self.waypoint_queue_size = self.get_parameter('waypoint_queue_size').value
        self.navigation_timeout = self.get_parameter('navigation_timeout').value

        # Waypoint queue
        self.waypoints = deque(maxlen=self.waypoint_queue_size)
        self.current_waypoint_index = 0
        self.robot_operational = True
        self.scan_data = None
        self.last_nav_time = self.get_clock().now()

        # Timer for navigation management
        self.nav_timer = self.create_timer(1.0, self.navigation_management_loop)

        self.get_logger().info('Navigation Manager Node Initialized')

    def scan_callback(self, msg):
        """Process laser scan for navigation safety"""
        self.scan_data = msg

    def status_callback(self, msg):
        """Update robot operational status"""
        self.robot_operational = msg.data

    def add_waypoint(self, x, y):
        """Add a waypoint to the navigation queue"""
        waypoint = Point()
        waypoint.x = x
        waypoint.y = y
        waypoint.z = 0.0

        self.waypoints.append(waypoint)
        self.get_logger().info(f'Added waypoint: ({x}, {y}), Queue size: {len(self.waypoints)}')

    def send_next_waypoint(self):
        """Send the next waypoint in the queue"""
        if self.current_waypoint_index >= len(self.waypoints):
            self.get_logger().info('All waypoints reached')
            return False

        waypoint = self.waypoints[self.current_waypoint_index]
        goal_msg = PoseStamped()
        goal_msg.header.stamp = self.get_clock().now().to_msg()
        goal_msg.header.frame_id = 'map'
        goal_msg.pose.position = waypoint

        # Set orientation to face the next waypoint if available
        if self.current_waypoint_index + 1 < len(self.waypoints):
            next_waypoint = self.waypoints[self.current_waypoint_index + 1]
            dx = next_waypoint.x - waypoint.x
            dy = next_waypoint.y - waypoint.y
            yaw = math.atan2(dy, dx)

            # Convert yaw to quaternion
            from tf_transformations import quaternion_from_euler
            quat = quaternion_from_euler(0, 0, yaw)
            goal_msg.pose.orientation.x = quat[0]
            goal_msg.pose.orientation.y = quat[1]
            goal_msg.pose.orientation.z = quat[2]
            goal_msg.pose.orientation.w = quat[3]

        self.nav_goal_pub.publish(goal_msg)
        self.last_nav_time = self.get_clock().now()

        self.get_logger().info(f'Sent waypoint {self.current_waypoint_index + 1}/{len(self.waypoints)}: ({waypoint.x}, {waypoint.y})')
        return True

    def navigation_management_loop(self):
        """Manage navigation process"""
        if not self.robot_operational:
            self.get_logger().warn('Robot not operational, pausing navigation')
            return

        if self.current_waypoint_index < len(self.waypoints):
            # Check for timeout
            time_since_last_nav = (self.get_clock().now() - self.last_nav_time).nanoseconds / 1e9
            if time_since_last_nav > self.navigation_timeout:
                self.get_logger().error('Navigation timeout - requesting emergency stop')
                self.request_emergency_stop()
                return

            # Check if we should advance to next waypoint
            # In a real system, this would be based on robot reaching current waypoint
            # For this example, we'll just send the next waypoint after some time
            if self.current_waypoint_index == 0 or time_since_last_nav > 5.0:  # 5 seconds per waypoint
                self.current_waypoint_index += 1
                if self.current_waypoint_index < len(self.waypoints):
                    self.send_next_waypoint()

    def request_emergency_stop(self):
        """Request emergency stop from robot"""
        stop_msg = Bool()
        stop_msg.data = True
        self.emergency_stop_pub.publish(stop_msg)
        self.get_logger().warn('Emergency stop requested')

def main(args=None):
    rclpy.init(args=args)
    node = NavigationManagerNode()

    # Add some example waypoints
    node.add_waypoint(1.0, 1.0)
    node.add_waypoint(2.0, 2.0)
    node.add_waypoint(3.0, 1.0)
    node.add_waypoint(4.0, 3.0)

    # Start navigation
    node.send_next_waypoint()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        node.get_logger().info('Shutting down navigation manager...')
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
```

#### 3. Sensor Fusion Node
```python
#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import LaserScan, Imu, BatteryState
from geometry_msgs.msg import Vector3Stamped, PointStamped
from std_msgs.msg import Float32
from rclpy.qos import QoSProfile, ReliabilityPolicy, DurabilityPolicy
import numpy as np
import statistics

class SensorFusionNode(Node):
    def __init__(self):
        super().__init__('sensor_fusion')

        # QoS profiles
        reliable_qos = QoSProfile(
            depth=10,
            reliability=ReliabilityPolicy.RELIABLE,
            durability=DurabilityPolicy.VOLATILE
        )

        best_effort_qos = QoSProfile(
            depth=1,
            reliability=ReliabilityPolicy.BEST_EFFORT,
            durability=DurabilityPolicy.VOLATILE
        )

        # Publishers
        self.fused_scan_pub = self.create_publisher(LaserScan, 'fused_scan', best_effort_qos)
        self.fused_imu_pub = self.create_publisher(Imu, 'fused_imu', reliable_qos)
        self.battery_status_pub = self.create_publisher(BatteryState, 'battery_status', reliable_qos)
        self.estimated_heading_pub = self.create_publisher(Float32, 'estimated_heading', reliable_qos)

        # Subscribers
        self.laser_scan_sub = self.create_subscription(LaserScan, 'scan', self.scan_callback, best_effort_qos)
        self.imu_sub = self.create_subscription(Imu, 'imu', self.imu_callback, reliable_qos)
        self.battery_sub = self.create_subscription(BatteryState, 'battery', self.battery_callback, reliable_qos)

        # Sensor buffers for fusion
        self.scan_buffer = []
        self.imu_buffer = []
        self.battery_buffer = []

        # Fusion parameters
        self.buffer_size = 10
        self.scan_variance_threshold = 0.1
        self.imu_variance_threshold = 0.05

        # Timers for fusion
        self.fusion_timer = self.create_timer(0.05, self.perform_fusion)  # 20Hz fusion

        self.get_logger().info('Sensor Fusion Node Initialized')

    def scan_callback(self, msg):
        """Process incoming laser scan data"""
        self.scan_buffer.append(msg)
        if len(self.scan_buffer) > self.buffer_size:
            self.scan_buffer.pop(0)

    def imu_callback(self, msg):
        """Process incoming IMU data"""
        self.imu_buffer.append(msg)
        if len(self.imu_buffer) > self.buffer_size:
            self.imu_buffer.pop(0)

    def battery_callback(self, msg):
        """Process incoming battery data"""
        self.battery_buffer.append(msg)
        if len(self.battery_buffer) > self.buffer_size:
            self.battery_buffer.pop(0)

    def perform_fusion(self):
        """Perform sensor fusion"""
        if len(self.scan_buffer) > 0:
            # Fuse laser scan data
            fused_scan = self.fuse_scan_data()
            if fused_scan:
                self.fused_scan_pub.publish(fused_scan)

        if len(self.imu_buffer) > 0:
            # Fuse IMU data
            fused_imu = self.fuse_imu_data()
            if fused_imu:
                self.fused_imu_pub.publish(fused_imu)
                # Publish estimated heading
                heading_msg = Float32()
                heading_msg.data = self.get_yaw_from_quaternion(fused_imu.orientation)
                self.estimated_heading_pub.publish(heading_msg)

        if len(self.battery_buffer) > 0:
            # Fuse battery data
            fused_battery = self.fuse_battery_data()
            if fused_battery:
                self.battery_status_pub.publish(fused_battery)

    def fuse_scan_data(self):
        """Fuse multiple laser scans to reduce noise"""
        if len(self.scan_buffer) == 0:
            return None

        # Get the most recent scan as baseline
        base_scan = self.scan_buffer[-1]
        fused_ranges = list(base_scan.ranges)

        # Average with previous scans where possible
        for i in range(len(fused_ranges)):
            valid_ranges = []
            for scan in self.scan_buffer:
                if i < len(scan.ranges) and not np.isnan(scan.ranges[i]) and not np.isinf(scan.ranges[i]):
                    valid_ranges.append(scan.ranges[i])

            if len(valid_ranges) > 0:
                # Use median to reduce outlier impact
                fused_ranges[i] = statistics.median(valid_ranges)

        # Create fused scan message
        fused_scan = LaserScan()
        fused_scan.header = base_scan.header
        fused_scan.angle_min = base_scan.angle_min
        fused_scan.angle_max = base_scan.angle_max
        fused_scan.angle_increment = base_scan.angle_increment
        fused_scan.time_increment = base_scan.time_increment
        fused_scan.scan_time = base_scan.scan_time
        fused_scan.range_min = base_scan.range_min
        fused_scan.range_max = base_scan.range_max
        fused_scan.ranges = fused_ranges
        fused_scan.intensities = base_scan.intensities  # Keep original intensities

        return fused_scan

    def fuse_imu_data(self):
        """Fuse multiple IMU readings to improve accuracy"""
        if len(self.imu_buffer) == 0:
            return None

        # Extract quaternions from buffer
        quats = []
        for imu_msg in self.imu_buffer:
            quat = [imu_msg.orientation.x, imu_msg.orientation.y,
                   imu_msg.orientation.z, imu_msg.orientation.w]
            quats.append(quat)

        # Average quaternions (simple averaging for demonstration)
        avg_quat = [sum(comp) / len(quats) for comp in zip(*quats)]

        # Normalize quaternion
        norm = sum(x*x for x in avg_quat) ** 0.5
        if norm > 0:
            avg_quat = [x/norm for x in avg_quat]

        # Calculate average angular velocities
        avg_angular_vel = Vector3Stamped()
        if len(self.imu_buffer) > 0:
            x_sum = sum(imu_msg.angular_velocity.x for imu_msg in self.imu_buffer)
            y_sum = sum(imu_msg.angular_velocity.y for imu_msg in self.imu_buffer)
            z_sum = sum(imu_msg.angular_velocity.z for imu_msg in self.imu_buffer)

            avg_angular_vel.vector.x = x_sum / len(self.imu_buffer)
            avg_angular_vel.vector.y = y_sum / len(self.imu_buffer)
            avg_angular_vel.vector.z = z_sum / len(self.imu_buffer)

        # Create fused IMU message
        fused_imu = Imu()
        fused_imu.header.stamp = self.get_clock().now().to_msg()
        fused_imu.header.frame_id = 'base_link'
        fused_imu.orientation.x = avg_quat[0]
        fused_imu.orientation.y = avg_quat[1]
        fused_imu.orientation.z = avg_quat[2]
        fused_imu.orientation.w = avg_quat[3]

        # Copy covariance matrices (average them)
        # For simplicity, using the last measurement's covariance
        last_imu = self.imu_buffer[-1]
        fused_imu.orientation_covariance = last_imu.orientation_covariance
        fused_imu.angular_velocity = avg_angular_vel.vector
        fused_imu.angular_velocity_covariance = last_imu.angular_velocity_covariance
        fused_imu.linear_acceleration = last_imu.linear_acceleration
        fused_imu.linear_acceleration_covariance = last_imu.linear_acceleration_covariance

        return fused_imu

    def fuse_battery_data(self):
        """Fuse multiple battery readings"""
        if len(self.battery_buffer) == 0:
            return None

        # Calculate average battery parameters
        voltage_sum = sum(bat.voltage for bat in self.battery_buffer)
        current_sum = sum(bat.current for bat in self.battery_buffer)
        charge_sum = sum(bat.charge for bat in self.battery_buffer)
        capacity_sum = sum(bat.capacity for bat in self.battery_buffer)
        percentage_sum = sum(bat.percentage for bat in self.battery_buffer)

        avg_voltage = voltage_sum / len(self.battery_buffer)
        avg_current = current_sum / len(self.battery_buffer)
        avg_charge = charge_sum / len(self.battery_buffer)
        avg_capacity = capacity_sum / len(self.battery_buffer)
        avg_percentage = percentage_sum / len(self.battery_buffer)

        # Create fused battery message
        fused_battery = BatteryState()
        fused_battery.header.stamp = self.get_clock().now().to_msg()
        fused_battery.header.frame_id = 'base_link'
        fused_battery.voltage = avg_voltage
        fused_battery.current = avg_current
        fused_battery.charge = avg_charge
        fused_battery.capacity = avg_capacity
        fused_battery.design_capacity = self.battery_buffer[-1].design_capacity
        fused_battery.percentage = avg_percentage
        fused_battery.power_supply_status = self.battery_buffer[-1].power_supply_status
        fused_battery.power_supply_health = self.battery_buffer[-1].power_supply_health
        fused_battery.power_supply_technology = self.battery_buffer[-1].power_supply_technology
        fused_battery.present = self.battery_buffer[-1].present

        return fused_battery

    def get_yaw_from_quaternion(self, q):
        """Extract yaw from quaternion"""
        siny_cosp = 2 * (q.w * q.z + q.x * q.y)
        cosy_cosp = 1 - 2 * (q.y * q.y + q.z * q.z)
        return math.atan2(siny_cosp, cosy_cosp)

def main(args=None):
    rclpy.init(args=args)
    node = SensorFusionNode()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        node.get_logger().info('Shutting down sensor fusion node...')
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
```

#### 4. Launch File for the Complete System
```python
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from ament_index_python.packages import get_package_share_directory
import os

def generate_launch_description():
    # Launch arguments
    use_sim_time = LaunchConfiguration('use_sim_time', default='false')
    robot_namespace = LaunchConfiguration('robot_namespace', default='mobile_robot')

    # Declare launch arguments
    declare_use_sim_time_arg = DeclareLaunchArgument(
        'use_sim_time',
        default_value='false',
        description='Use simulation time'
    )

    declare_robot_namespace_arg = DeclareLaunchArgument(
        'robot_namespace',
        default_value='mobile_robot',
        description='Robot namespace'
    )

    # Robot controller node
    robot_controller = Node(
        package='warehouse_navigation_pkg',
        executable='robot_controller',
        name='robot_controller',
        namespace=robot_namespace,
        parameters=[
            {'use_sim_time': use_sim_time},
            {'max_linear_velocity': 0.5},
            {'max_angular_velocity': 0.8},
            {'safety_distance': 0.5},
            {'robot_radius': 0.3}
        ],
        remappings=[
            ('scan', 'laser_scan'),
            ('odom', 'odometry'),
            ('cmd_vel', 'cmd_velocity')
        ],
        output='screen'
    )

    # Navigation manager node
    navigation_manager = Node(
        package='warehouse_navigation_pkg',
        executable='navigation_manager',
        name='navigation_manager',
        namespace=robot_namespace,
        parameters=[
            {'use_sim_time': use_sim_time},
            {'waypoint_queue_size': 10},
            {'navigation_timeout': 30.0}
        ],
        output='screen'
    )

    # Sensor fusion node
    sensor_fusion = Node(
        package='warehouse_navigation_pkg',
        executable='sensor_fusion',
        name='sensor_fusion',
        namespace=robot_namespace,
        parameters=[
            {'use_sim_time': use_sim_time},
            {'buffer_size': 10}
        ],
        output='screen'
    )

    # Launch description
    ld = LaunchDescription()

    # Add arguments
    ld.add_action(declare_use_sim_time_arg)
    ld.add_action(declare_robot_namespace_arg)

    # Add nodes
    ld.add_action(robot_controller)
    ld.add_action(navigation_manager)
    ld.add_action(sensor_fusion)

    return ld
```

### Running the Example

#### 1. Building the System
```bash
# Navigate to your ROS 2 workspace
cd ~/ros2_workspace

# Build the package
colcon build --packages-select warehouse_navigation_pkg

# Source the workspace
source install/setup.bash
```

#### 2. Running the Complete System
```bash
# Terminal 1: Launch the complete system
ros2 launch warehouse_navigation_pkg warehouse_navigation.launch.py

# Terminal 2: Send a navigation command
ros2 topic pub /mobile_robot/nav_goal geometry_msgs/PoseStamped "header:
  stamp:
    sec: 0
    nanosec: 0
  frame_id: 'map'
pose:
  position:
    x: 5.0
    y: 3.0
    z: 0.0
  orientation:
    x: 0.0
    y: 0.0
    z: 0.0
    w: 1.0"
```

### System Architecture Analysis

#### Component Interactions
```
┌─────────────────────────────────────────────────────────────────────────┐
│                        Warehouse Navigation System                      │
├─────────────────────────────────────────────────────────────────────────┤
│  ┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐    │
│  │  Navigation     │◄──►│  Robot          │◄──►│  Sensor         │    │
│  │  Manager        │    │  Controller     │    │  Fusion         │    │
│  │  (High-level)   │    │  (Mid-level)    │    │  (Low-level)    │    │
│  └─────────────────┘    └─────────────────┘    └─────────────────┘    │
│         │                       │                       │              │
│         ▼                       ▼                       ▼              │
│  ┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐    │
│  │  Waypoint       │    │  Motion         │    │  Sensor         │    │
│  │  Management     │    │  Control        │    │  Processing     │    │
│  │  (Path Planning)│    │  (Navigation)   │    │  (Data Fusion)  │    │
│  └─────────────────┘    └─────────────────┘    └─────────────────┘    │
└─────────────────────────────────────────────────────────────────────────┘
```

#### Communication Patterns Used
1. **Topics**: For streaming sensor data and velocity commands
2. **Parameters**: For configuration of robot limits and safety distances
3. **Services**: For waypoint management (not shown but could be added)
4. **Actions**: For long-running navigation tasks (could be added)

### Key Architecture Lessons

1. **Modularity**: Each component has a single responsibility
2. **Loose Coupling**: Components communicate through standard interfaces
3. **QoS Considerations**: Different data types use appropriate QoS profiles
4. **Safety Integration**: Multiple safety layers (collision detection, emergency stops)
5. **Real-time Performance**: Appropriate control frequencies for different tasks
6. **Parameter Management**: Configurable system parameters for easy tuning

This practical example demonstrates how ROS 2's architectural concepts come together to create a functional autonomous navigation system, showing the practical application of nodes, topics, QoS policies, parameters, and system integration in a real-world robotic application.