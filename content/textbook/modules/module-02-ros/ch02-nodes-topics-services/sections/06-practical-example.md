# Practical Example

## Mobile Robot Navigation System with Multiple Communication Patterns

### Scenario: Warehouse Navigation Robot

This practical example demonstrates a complete mobile robot navigation system that incorporates all three main ROS 2 communication patterns: topics for continuous sensor data and command streaming, services for discrete configuration changes, and actions for goal-oriented navigation tasks.

### Complete System Implementation

#### 1. Robot Controller Node (Publisher/Subscriber)
```python
#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, ReliabilityPolicy, DurabilityPolicy
from std_msgs.msg import String, Bool
from sensor_msgs.msg import LaserScan
from geometry_msgs.msg import Twist, PoseStamped
from nav_msgs.msg import Odometry
from std_srvs.srv import SetBool, Trigger
import math
import numpy as np

class RobotControllerNode(Node):
    def __init__(self):
        super().__init__('robot_controller')

        # Define QoS profiles
        reliable_qos = QoSProfile(
            reliability=ReliabilityPolicy.RELIABLE,
            durability=DurabilityPolicy.VOLATILE,
            depth=10
        )

        best_effort_qos = QoSProfile(
            reliability=ReliabilityPolicy.BEST_EFFORT,
            durability=DurabilityPolicy.VOLATILE,
            depth=1
        )

        # Publishers
        self.cmd_vel_pub = self.create_publisher(Twist, 'cmd_vel', reliable_qos)
        self.status_pub = self.create_publisher(String, 'robot_status', reliable_qos)
        self.safety_pub = self.create_publisher(Bool, 'safety_status', reliable_qos)

        # Subscribers
        self.scan_sub = self.create_subscription(LaserScan, 'scan', self.scan_callback, best_effort_qos)
        self.odom_sub = self.create_subscription(Odometry, 'odom', self.odom_callback, reliable_qos)

        # Services
        self.emergency_stop_srv = self.create_service(SetBool, 'emergency_stop', self.emergency_stop_callback)
        self.reset_srv = self.create_service(Trigger, 'reset', self.reset_callback)

        # Parameters
        self.declare_parameter('max_linear_velocity', 0.5)
        self.declare_parameter('max_angular_velocity', 0.8)
        self.declare_parameter('safety_distance', 0.5)
        self.declare_parameter('robot_radius', 0.3)

        # State variables
        self.scan_data = None
        self.odom_data = None
        self.current_pose = None
        self.current_twist = None
        self.target_pose = None
        self.is_navigating = False
        self.emergency_stop_active = False
        self.current_state = "IDLE"

        # Get parameter values
        self.max_linear_vel = self.get_parameter('max_linear_velocity').value
        self.max_angular_vel = self.get_parameter('max_angular_velocity').value
        self.safety_distance = self.get_parameter('safety_distance').value
        self.robot_radius = self.get_parameter('robot_radius').value

        # Control timer (50 Hz)
        self.control_timer = self.create_timer(0.02, self.control_loop)

        self.get_logger().info('Robot Controller initialized')

    def scan_callback(self, msg):
        """Process laser scan data"""
        self.scan_data = msg

    def odom_callback(self, msg):
        """Process odometry data"""
        self.odom_data = msg
        self.current_pose = msg.pose.pose
        self.current_twist = msg.twist.twist

    def emergency_stop_callback(self, request, response):
        """Handle emergency stop service request"""
        self.emergency_stop_active = request.data
        self.current_state = "EMERGENCY_STOP" if request.data else "IDLE"

        # Stop robot immediately if emergency stop is activated
        if request.data:
            stop_cmd = Twist()
            self.cmd_vel_pub.publish(stop_cmd)
            self.get_logger().warn('EMERGENCY STOP ACTIVATED')
        else:
            self.get_logger().info('Emergency stop cleared')

        response.success = True
        response.message = f'Emergency stop {"activated" if request.data else "cleared"}'
        return response

    def reset_callback(self, request, response):
        """Handle reset service request"""
        self.emergency_stop_active = False
        self.is_navigating = False
        self.current_state = "IDLE"
        self.target_pose = None

        # Stop robot
        stop_cmd = Twist()
        self.cmd_vel_pub.publish(stop_cmd)

        self.get_logger().info('System reset to IDLE state')

        response.success = True
        response.message = 'System reset successfully'
        return response

    def set_target(self, x, y):
        """Set navigation target (would normally come from action or service)"""
        if self.target_pose is None:
            self.target_pose = (x, y)
            self.is_navigating = True
            self.current_state = "NAVIGATING"
            self.get_logger().info(f'Setting navigation target to: ({x}, {y})')

    def get_yaw_from_quaternion(self, q):
        """Extract yaw from quaternion"""
        siny_cosp = 2 * (q.w * q.z + q.x * q.y)
        cosy_cosp = 1 - 2 * (q.y * q.y + q.z * q.z)
        return math.atan2(siny_cosp, cosy_cosp)

    def check_collision_risk(self):
        """Check for collision risk based on laser scan"""
        if not self.scan_data or self.emergency_stop_active:
            return False

        # Check front sector for obstacles
        front_idx = len(self.scan_data.ranges) // 2
        scan_window = 30  # Check 30 rays around front

        for i in range(max(0, front_idx - scan_window), min(len(self.scan_data.ranges), front_idx + scan_window)):
            if i < len(self.scan_data.ranges) and not math.isnan(self.scan_data.ranges[i]):
                if self.scan_data.ranges[i] < (self.safety_distance + self.robot_radius):
                    return True

        return False

    def control_loop(self):
        """Main control loop"""
        if not self.current_pose or self.emergency_stop_active:
            # Publish zero velocity when stopped
            cmd = Twist()
            self.cmd_vel_pub.publish(cmd)

            # Update status
            status_msg = String()
            status_msg.data = f'State: {self.current_state}, Emergency: STOP'
            self.status_pub.publish(status_msg)

            safety_msg = Bool()
            safety_msg.data = False
            self.safety_pub.publish(safety_msg)
            return

        # Check for collision risk
        if self.check_collision_risk():
            self.get_logger().warn('Collision risk detected! Stopping robot.')
            cmd = Twist()
            self.cmd_vel_pub.publish(cmd)

            # Update status
            status_msg = String()
            status_msg.data = 'State: COLLISION_RISK, Emergency: STOP'
            self.status_pub.publish(status_msg)

            safety_msg = Bool()
            safety_msg.data = False
            self.safety_pub.publish(safety_msg)
            return

        # Navigation logic
        cmd = Twist()

        if self.is_navigating and self.target_pose:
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
                self.is_navigating = False
                self.current_state = "TARGET_REACHED"
                self.get_logger().info(f'Target reached: ({target_x}, {target_y})')
        else:
            # Not navigating, just maintain position
            cmd.linear.x = 0.0
            cmd.angular.z = 0.0

        # Publish command
        self.cmd_vel_pub.publish(cmd)

        # Update status
        status_msg = String()
        status_msg.data = (
            f'State: {self.current_state}, '
            f'Pos: ({current_x:.2f}, {current_y:.2f}), '
            f'Dist: {distance_to_target:.2f}, '
            f'Cmd: ({cmd.linear.x:.2f}, {cmd.angular.z:.2f})'
        )
        self.status_pub.publish(status_msg)

        # Update safety status
        safety_msg = Bool()
        safety_msg.data = not self.emergency_stop_active
        self.safety_pub.publish(safety_msg)

def main(args=None):
    rclpy.init(args=args)
    node = RobotControllerNode()

    # Set an initial target for demonstration
    node.set_target(2.0, 2.0)

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        node.get_logger().info('Shutting down robot controller...')
    finally:
        # Stop robot before shutdown
        stop_cmd = Twist()
        node.cmd_vel_pub.publish(stop_cmd)
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
```

#### 2. Navigation Action Server
```python
#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from rclpy.action import ActionServer, GoalResponse, CancelResponse
from rclpy.qos import QoSProfile, ReliabilityPolicy
from geometry_msgs.msg import PoseStamped
from nav2_msgs.action import NavigateToPose  # Using custom action definition
from std_msgs.msg import String
import math

class NavigationActionServer(Node):
    def __init__(self):
        super().__init__('navigation_action_server')

        # Publisher for navigation target
        qos = QoSProfile(reliability=ReliabilityPolicy.RELIABLE, depth=10)
        self.nav_target_pub = self.create_publisher(PoseStamped, 'navigation_target', qos)

        # Action server for navigation
        self._action_server = ActionServer(
            self,
            NavigateToPose,  # This would be a custom action type
            'navigate_to_pose',
            self.execute_callback,
            goal_callback=self.goal_callback,
            cancel_callback=self.cancel_callback
        )

        # State tracking
        self.current_goal = None
        self.is_executing = False

        self.get_logger().info('Navigation Action Server initialized')

    def goal_callback(self, goal_request):
        """Accept or reject navigation goal"""
        self.get_logger().info(f'Received navigation goal: {goal_request.pose.pose.position.x}, {goal_request.pose.pose.position.y}')
        return GoalResponse.ACCEPT

    def cancel_callback(self, goal_handle):
        """Accept or reject goal cancellation"""
        self.get_logger().info('Received navigation goal cancellation request')
        return CancelResponse.ACCEPT

    def execute_callback(self, goal_handle):
        """Execute navigation goal"""
        self.get_logger().info('Executing navigation goal...')

        # Update state
        self.current_goal = goal_handle
        self.is_executing = True

        # Publish the navigation target to the controller
        target_msg = PoseStamped()
        target_msg.header.stamp = self.get_clock().now().to_msg()
        target_msg.header.frame_id = 'map'
        target_msg.pose = goal_handle.request.pose  # Assuming the same structure
        self.nav_target_pub.publish(target_msg)

        # Initialize feedback
        feedback_msg = NavigateToPose.Feedback()

        # Simulate navigation progress
        for i in range(100):
            if goal_handle.is_cancel_requested:
                goal_handle.canceled()
                self.get_logger().info('Navigation goal canceled')
                self.is_executing = False
                result = NavigateToPose.Result()
                result.result_code = 2  # CANCELED
                return result

            # Simulate progress (in a real system, this would be based on actual robot position)
            feedback_msg.current_pose = goal_handle.request.pose  # Placeholder
            feedback_msg.distance_remaining = 1.0 - (i * 0.01)  # Simulated distance
            goal_handle.publish_feedback(feedback_msg)

            # Small delay to simulate processing
            from time import sleep
            sleep(0.1)

        # Complete successfully
        goal_handle.succeed()
        result = NavigateToPose.Result()
        result.result_code = 1  # SUCCESS
        self.get_logger().info('Navigation goal completed successfully')

        self.is_executing = False
        self.current_goal = None
        return result

def main(args=None):
    rclpy.init(args=args)
    node = NavigationActionServer()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        node.get_logger().info('Shutting down navigation action server...')
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
```

#### 3. System Monitor Node
```python
#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, ReliabilityPolicy
from std_msgs.msg import String, Bool
from sensor_msgs.msg import LaserScan
from geometry_msgs.msg import Twist
from std_srvs.srv import SetBool, Trigger
import time

class SystemMonitorNode(Node):
    def __init__(self):
        super().__init__('system_monitor')

        # QoS profile
        qos = QoSProfile(reliability=ReliabilityPolicy.RELIABLE, depth=10)

        # Subscribers
        self.status_sub = self.create_subscription(String, 'robot_status', self.status_callback, qos)
        self.safety_sub = self.create_subscription(Bool, 'safety_status', self.safety_callback, qos)

        # Publishers
        self.alert_pub = self.create_publisher(String, 'system_alerts', qos)

        # Services
        self.system_check_srv = self.create_service(Trigger, 'system_check', self.system_check_callback)

        # State variables
        self.last_status = None
        self.safety_status = True
        self.last_alert_time = time.time()

        # Timer for monitoring
        self.monitor_timer = self.create_timer(1.0, self.monitor_system)

        self.get_logger().info('System Monitor initialized')

    def status_callback(self, msg):
        """Process robot status updates"""
        self.last_status = msg.data
        self.get_logger().debug(f'Received status: {msg.data}')

    def safety_callback(self, msg):
        """Process safety status updates"""
        self.safety_status = msg.data
        if not self.safety_status:
            self.get_logger().warn('SAFETY SYSTEM REPORTED ISSUE!')

    def system_check_callback(self, request, response):
        """Perform system check and return results"""
        self.get_logger().info('Performing system check...')

        # Simulate system check
        status_ok = True
        if not self.safety_status:
            status_ok = False
            self.get_logger().error('SAFETY SYSTEM FAILURE DETECTED!')

        response.success = status_ok
        response.message = 'System check completed' if status_ok else 'System check failed - safety issue detected'

        return response

    def monitor_system(self):
        """Monitor system status and alert if issues detected"""
        current_time = time.time()

        if not self.safety_status:
            # Safety issue detected
            alert_msg = String()
            alert_msg.data = 'CRITICAL: SAFETY SYSTEM INACTIVE'
            self.alert_pub.publish(alert_msg)
            self.get_logger().fatal('CRITICAL SAFETY ALERT!')
        elif not self.last_status:
            # No status updates received
            if current_time - self.last_alert_time > 5:  # Only alert every 5 seconds
                alert_msg = String()
                alert_msg.data = 'WARNING: NO STATUS UPDATES RECEIVED'
                self.alert_pub.publish(alert_msg)
                self.get_logger().warn('No status updates received')
                self.last_alert_time = current_time

        # Log system status periodically
        if self.last_status:
            self.get_logger().info(f'System Status: {self.last_status}')

def main(args=None):
    rclpy.init(args=args)
    node = SystemMonitorNode()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        node.get_logger().info('Shutting down system monitor...')
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
```

#### 4. Launch File for Complete System
```python
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, RegisterEventHandler
from launch.event_handlers import OnProcessStart
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from ament_index_python.packages import get_package_share_directory
import os

def generate_launch_description():
    # Launch arguments
    use_sim_time = LaunchConfiguration('use_sim_time', default='false')
    robot_namespace = LaunchConfiguration('robot_namespace', default='robot1')

    # Declare launch arguments
    declare_use_sim_time_arg = DeclareLaunchArgument(
        'use_sim_time',
        default_value='false',
        description='Use simulation time'
    )

    declare_robot_namespace_arg = DeclareLaunchArgument(
        'robot_namespace',
        default_value='robot1',
        description='Robot namespace'
    )

    # Robot controller node
    robot_controller = Node(
        package='navigation_example_pkg',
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

    # Navigation action server node
    navigation_action_server = Node(
        package='navigation_example_pkg',
        executable='navigation_action_server',
        name='navigation_action_server',
        namespace=robot_namespace,
        parameters=[
            {'use_sim_time': use_sim_time}
        ],
        output='screen'
    )

    # System monitor node
    system_monitor = Node(
        package='navigation_example_pkg',
        executable='system_monitor',
        name='system_monitor',
        namespace=robot_namespace,
        parameters=[
            {'use_sim_time': use_sim_time}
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
    ld.add_action(navigation_action_server)
    ld.add_action(system_monitor)

    return ld
```

### Running the Example

#### 1. Building the Package
```bash
# Create the package
ros2 pkg create --build-type ament_python navigation_example_pkg

# Add the nodes to the package
# (Copy the Python files into the package's Python directory)

# Build the package
colcon build --packages-select navigation_example_pkg

# Source the workspace
source install/setup.bash
```

#### 2. Running Individual Nodes
```bash
# Terminal 1: Run the robot controller
ros2 run navigation_example_pkg robot_controller

# Terminal 2: Run the navigation action server
ros2 run navigation_example_pkg navigation_action_server

# Terminal 3: Run the system monitor
ros2 run navigation_example_pkg system_monitor
```

#### 3. Running with Launch File
```bash
# Run the complete system
ros2 launch navigation_example_pkg navigation_system.launch.py
```

#### 4. Interacting with the System
```bash
# Send a service call to emergency stop
ros2 service call /robot1/emergency_stop std_srvs/SetBool "{data: true}"

# Send a service call to reset
ros2 service call /robot1/reset std_srvs/Trigger

# Check system status
ros2 topic echo /robot1/robot_status

# Send a navigation action goal (using custom action client)
# This would require a separate action client node
```

### Communication Pattern Analysis

#### Topic Usage
- **`/scan`**: Sensor data streaming (LIDAR)
- **`/cmd_vel`**: Command streaming to robot
- **`/robot_status`**: Status updates from controller
- **`/safety_status`**: Safety status broadcasts
- **`/system_alerts`**: System alerts from monitor

#### Service Usage
- **`/emergency_stop`**: Immediate robot stopping
- **`/reset`**: System reset
- **`/system_check`**: System status verification

#### Action Usage
- **`/navigate_to_pose`**: Goal-oriented navigation with feedback

### Key Implementation Features

1. **Safety Integration**: Multiple safety layers including emergency stop and collision detection
2. **Modular Design**: Separate nodes for different responsibilities
3. **Parameter Configuration**: Configurable robot parameters
4. **QoS Considerations**: Appropriate QoS profiles for different data types
5. **Error Handling**: Proper error handling and recovery
6. **Monitoring**: System status monitoring and alerts

### Performance Considerations

- **Control Frequency**: 50Hz for smooth robot control
- **Sensor Processing**: Asynchronous processing to avoid blocking
- **QoS Configuration**: Appropriate profiles for real-time requirements
- **Resource Management**: Efficient memory and CPU usage

This practical example demonstrates how to effectively combine all three ROS 2 communication patterns in a real-world application, showing how topics, services, and actions work together to create a complete robotic system with proper safety, monitoring, and control capabilities.