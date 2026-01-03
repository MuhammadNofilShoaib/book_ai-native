# Implementation Details

## Implementing ROS 2 Communication Patterns

### Node Implementation Patterns

#### Basic Node Structure with All Communication Types
```python
#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, ReliabilityPolicy, DurabilityPolicy, HistoryPolicy
from rclpy.action import ActionServer, GoalResponse, CancelResponse
from rclpy.parameter import Parameter

from std_msgs.msg import String, Bool, Float32
from sensor_msgs.msg import LaserScan
from geometry_msgs.msg import Twist
from std_srvs.srv import SetBool, Trigger
from example_interfaces.action import Fibonacci

import threading
import time
from enum import Enum


class RobotState(Enum):
    IDLE = 0
    MOVING = 1
    PROCESSING = 2
    EMERGENCY_STOP = 3


class CompleteCommunicationNode(Node):
    def __init__(self):
        super().__init__('complete_communication_node')

        # Define QoS profiles
        self.define_qos_profiles()

        # Declare parameters
        self.declare_parameters()

        # Initialize state
        self.current_state = RobotState.IDLE
        self.scan_data = None
        self.last_command_time = self.get_clock().now()

        # Initialize publishers
        self.initialize_publishers()

        # Initialize subscribers
        self.initialize_subscribers()

        # Initialize services
        self.initialize_services()

        # Initialize actions
        self.initialize_actions()

        # Initialize timers
        self.initialize_timers()

        # Initialize parameter callbacks
        self.add_on_set_parameters_callback(self.parameter_callback)

        self.get_logger().info('Complete Communication Node initialized')

    def define_qos_profiles(self):
        """Define QoS profiles for different communication patterns"""
        # Reliable communication for critical data
        self.reliable_qos = QoSProfile(
            reliability=ReliabilityPolicy.RELIABLE,
            durability=DurabilityPolicy.VOLATILE,
            history=HistoryPolicy.KEEP_LAST,
            depth=10
        )

        # Best-effort for high-frequency sensor data
        self.best_effort_qos = QoSProfile(
            reliability=ReliabilityPolicy.BEST_EFFORT,
            durability=DurabilityPolicy.VOLATILE,
            history=HistoryPolicy.KEEP_LAST,
            depth=1
        )

        # Transient local for configuration data
        self.transient_qos = QoSProfile(
            reliability=ReliabilityPolicy.RELIABLE,
            durability=DurabilityPolicy.TRANSIENT_LOCAL,
            history=HistoryPolicy.KEEP_ALL
        )

    def declare_parameters(self):
        """Declare and initialize parameters"""
        self.declare_parameter('robot_name', 'default_robot')
        self.declare_parameter('max_linear_velocity', 0.5)
        self.declare_parameter('max_angular_velocity', 0.8)
        self.declare_parameter('safety_distance', 0.5)
        self.declare_parameter('robot_radius', 0.3)
        self.declare_parameter('control_frequency', 50)
        self.declare_parameter('enable_safety', True)

        # Get parameter values
        self.robot_name = self.get_parameter('robot_name').value
        self.max_linear_vel = self.get_parameter('max_linear_velocity').value
        self.max_angular_vel = self.get_parameter('max_angular_velocity').value
        self.safety_distance = self.get_parameter('safety_distance').value
        self.robot_radius = self.get_parameter('robot_radius').value
        self.control_freq = self.get_parameter('control_frequency').value
        self.enable_safety = self.get_parameter('enable_safety').value

    def initialize_publishers(self):
        """Initialize all publishers"""
        # Command publisher
        self.cmd_vel_pub = self.create_publisher(Twist, 'cmd_vel', self.reliable_qos)

        # Status publisher
        self.status_pub = self.create_publisher(String, 'robot_status', self.reliable_qos)

        # Diagnostic publisher
        self.diag_pub = self.create_publisher(String, 'diagnostics', self.reliable_qos)

        # Safety publisher
        self.safety_pub = self.create_publisher(Bool, 'safety_status', self.reliable_qos)

    def initialize_subscribers(self):
        """Initialize all subscribers"""
        # Laser scan subscriber
        self.scan_sub = self.create_subscription(
            LaserScan,
            'scan',
            self.scan_callback,
            self.best_effort_qos
        )

    def initialize_services(self):
        """Initialize all services"""
        # Emergency stop service
        self.emergency_stop_srv = self.create_service(
            SetBool,
            'emergency_stop',
            self.emergency_stop_callback
        )

        # Reset service
        self.reset_srv = self.create_service(
            Trigger,
            'reset',
            self.reset_callback
        )

        # Velocity control service
        self.vel_control_srv = self.create_service(
            SetBool,
            'velocity_control',
            self.velocity_control_callback
        )

    def initialize_actions(self):
        """Initialize all actions"""
        # Navigation action server
        self.nav_action_server = ActionServer(
            self,
            Fibonacci,  # Using Fibonacci as example - would be custom navigation action
            'navigate_to_pose',
            self.navigate_execute_callback,
            goal_callback=self.navigate_goal_callback,
            cancel_callback=self.navigate_cancel_callback
        )

    def initialize_timers(self):
        """Initialize all timers"""
        # Main control loop timer
        self.control_timer = self.create_timer(
            1.0 / self.control_freq,
            self.control_loop
        )

        # Diagnostics timer
        self.diag_timer = self.create_timer(
            1.0,  # 1 Hz
            self.diagnostics_loop
        )

    def parameter_callback(self, params):
        """Validate and apply parameter changes"""
        from rcl_interfaces.msg import SetParametersResult

        for param in params:
            if param.name == 'max_linear_velocity':
                if param.value < 0.0 or param.value > 5.0:
                    return SetParametersResult(successful=False, reason='Max linear velocity out of range')
            elif param.name == 'max_angular_velocity':
                if param.value < 0.0 or param.value > 2.0:
                    return SetParametersResult(successful=False, reason='Max angular velocity out of range')
            elif param.name == 'safety_distance':
                if param.value < 0.1 or param.value > 2.0:
                    return SetParametersResult(successful=False, reason='Safety distance out of range')

        # Update local values
        self.max_linear_vel = self.get_parameter('max_linear_velocity').value
        self.max_angular_vel = self.get_parameter('max_angular_velocity').value
        self.safety_distance = self.get_parameter('safety_distance').value
        self.robot_radius = self.get_parameter('robot_radius').value
        self.enable_safety = self.get_parameter('enable_safety').value

        return SetParametersResult(successful=True)

    def scan_callback(self, msg):
        """Process laser scan data"""
        self.scan_data = msg

    def emergency_stop_callback(self, request, response):
        """Handle emergency stop service request"""
        if request.data:
            self.current_state = RobotState.EMERGENCY_STOP
            self.get_logger().warn('EMERGENCY STOP ACTIVATED')

            # Stop robot immediately
            stop_cmd = Twist()
            self.cmd_vel_pub.publish(stop_cmd)
        else:
            self.current_state = RobotState.IDLE
            self.get_logger().info('Emergency stop cleared')

        response.success = True
        response.message = f'Emergency stop {"activated" if request.data else "cleared"}'
        return response

    def reset_callback(self, request, response):
        """Handle reset service request"""
        self.current_state = RobotState.IDLE
        self.get_logger().info('System reset to IDLE state')

        response.success = True
        response.message = 'System reset successfully'
        return response

    def velocity_control_callback(self, request, response):
        """Handle velocity control service request"""
        if request.data:
            # Enable velocity control
            self.get_logger().info('Velocity control enabled')
        else:
            # Disable velocity control
            self.get_logger().info('Velocity control disabled')
            # Stop robot if currently moving
            if self.current_state == RobotState.MOVING:
                stop_cmd = Twist()
                self.cmd_vel_pub.publish(stop_cmd)
                self.current_state = RobotState.IDLE

        response.success = True
        response.message = f'Velocity control {"enabled" if request.data else "disabled"}'
        return response

    def navigate_goal_callback(self, goal_request):
        """Accept or reject navigation goal"""
        self.get_logger().info(f'Received navigation goal request with order: {goal_request.order}')

        if self.current_state == RobotState.EMERGENCY_STOP:
            self.get_logger().warn('Rejecting goal due to emergency stop state')
            return GoalResponse.REJECT

        return GoalResponse.ACCEPT

    def navigate_cancel_callback(self, goal_handle):
        """Accept or reject navigation goal cancellation"""
        self.get_logger().info('Received navigation goal cancellation request')
        return CancelResponse.ACCEPT

    def navigate_execute_callback(self, goal_handle):
        """Execute navigation goal"""
        self.get_logger().info('Executing navigation goal')

        # Update state
        original_state = self.current_state
        self.current_state = RobotState.PROCESSING

        # Initialize feedback
        feedback_msg = Fibonacci.Feedback()
        feedback_msg.sequence = [0, 1]

        # Initialize result
        result = Fibonacci.Result()
        result.sequence = []

        # Execute the goal with cancellation checking
        for i in range(1, goal_handle.request.order):
            if goal_handle.is_cancel_requested:
                goal_handle.canceled()
                self.get_logger().info('Navigation goal canceled')

                # Restore original state
                self.current_state = original_state
                return result

            # Calculate next Fibonacci number (simulating navigation progress)
            next_num = feedback_msg.sequence[-1] + feedback_msg.sequence[-2]
            feedback_msg.sequence.append(next_num)

            # Publish feedback
            goal_handle.publish_feedback(feedback_msg)

            # Simulate processing time
            time.sleep(0.1)

        # Complete successfully
        goal_handle.succeed()
        result.sequence = feedback_msg.sequence
        self.get_logger().info(f'Navigation completed: {result.sequence}')

        # Restore original state
        self.current_state = original_state
        return result

    def control_loop(self):
        """Main control loop"""
        if self.current_state == RobotState.EMERGENCY_STOP:
            # Emergency stop - publish zero velocity
            cmd = Twist()
            self.cmd_vel_pub.publish(cmd)
            return

        # Example control logic
        cmd = Twist()

        # Simple obstacle avoidance based on scan data
        if self.scan_data and self.is_obstacle_ahead():
            cmd.linear.x = 0.0
            cmd.angular.z = 0.5  # Turn to avoid obstacle
            self.get_logger().warn('Obstacle detected - turning to avoid')
        else:
            # Move forward if clear
            cmd.linear.x = 0.2
            cmd.angular.z = 0.0

        # Apply velocity limits
        cmd.linear.x = max(min(cmd.linear.x, self.max_linear_vel), -self.max_linear_vel)
        cmd.angular.z = max(min(cmd.angular.z, self.max_angular_vel), -self.max_angular_vel)

        # Publish command
        self.cmd_vel_pub.publish(cmd)

        # Update status
        status_msg = String()
        status_msg.data = f'State: {self.current_state.name}, Cmd: ({cmd.linear.x:.2f}, {cmd.angular.z:.2f})'
        self.status_pub.publish(status_msg)

        # Update safety status
        safety_msg = Bool()
        safety_msg.data = (self.current_state != RobotState.EMERGENCY_STOP)
        self.safety_pub.publish(safety_msg)

        # Update last command time
        self.last_command_time = self.get_clock().now()

    def is_obstacle_ahead(self):
        """Check if there's an obstacle in front of the robot"""
        if not self.scan_data:
            return False

        # Check the front sector of the scan
        front_idx = len(self.scan_data.ranges) // 2
        scan_window = 10  # Check 20 rays around front

        for i in range(max(0, front_idx - scan_window), min(len(self.scan_data.ranges), front_idx + scan_window)):
            if i < len(self.scan_data.ranges) and not math.isnan(self.scan_data.ranges[i]):
                if self.scan_data.ranges[i] < (self.safety_distance + self.robot_radius):
                    return True

        return False

    def diagnostics_loop(self):
        """Publish diagnostic information"""
        current_time = self.get_clock().now()
        elapsed = (current_time - self.last_command_time).nanoseconds / 1e9

        diag_msg = String()
        diag_msg.data = (
            f'Diag: State={self.current_state.name}, '
            f'Freq={self.control_freq}Hz, '
            f'Elapsed={elapsed:.2f}s, '
            f'Safety={not self.current_state == RobotState.EMERGENCY_STOP}'
        )

        self.diag_pub.publish(diag_msg)

    def destroy_node(self):
        """Clean up resources when node is destroyed"""
        self.get_logger().info('Cleaning up node resources...')

        # Destroy action server
        self.nav_action_server.destroy()

        super().destroy_node()


def main(args=None):
    """Main function to run the complete communication node"""
    rclpy.init(args=args)

    node = CompleteCommunicationNode()

    try:
        node.get_logger().info('Starting complete communication node...')
        rclpy.spin(node)
    except KeyboardInterrupt:
        node.get_logger().info('Received interrupt signal')
    except Exception as e:
        node.get_logger().error(f'Unexpected error: {e}')
    finally:
        node.get_logger().info('Shutting down node...')
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
```

### Topic Implementation Patterns

#### Publisher Implementation
```python
#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, ReliabilityPolicy, DurabilityPolicy, HistoryPolicy
from std_msgs.msg import String, Float32
from sensor_msgs.msg import LaserScan
from geometry_msgs.msg import Twist
import time
import threading


class PublisherNode(Node):
    def __init__(self):
        super().__init__('publisher_node')

        # Define QoS profiles for different use cases
        self.reliable_qos = QoSProfile(
            reliability=ReliabilityPolicy.RELIABLE,
            durability=DurabilityPolicy.VOLATILE,
            history=HistoryPolicy.KEEP_LAST,
            depth=10
        )

        self.best_effort_qos = QoSProfile(
            reliability=ReliabilityPolicy.BEST_EFFORT,
            durability=DurabilityPolicy.VOLATILE,
            history=HistoryPolicy.KEEP_LAST,
            depth=1
        )

        # Create publishers with appropriate QoS
        self.status_pub = self.create_publisher(String, 'robot_status', self.reliable_qos)
        self.sensor_pub = self.create_publisher(Float32, 'sensor_value', self.best_effort_qos)
        self.scan_pub = self.create_publisher(LaserScan, 'scan', self.best_effort_qos)

        # Timer for publishing data
        self.publish_timer = self.create_timer(0.1, self.publish_data)  # 10Hz

        # Counter for publishing
        self.counter = 0

        self.get_logger().info('Publisher node initialized')

    def publish_data(self):
        """Publish data with appropriate message types"""
        # Publish status message
        status_msg = String()
        status_msg.data = f'Running iteration {self.counter}'
        self.status_pub.publish(status_msg)

        # Publish sensor value
        sensor_msg = Float32()
        sensor_msg.data = float(self.counter % 100) / 10.0  # Value 0.0 to 9.9
        self.sensor_pub.publish(sensor_msg)

        # Publish simulated scan data
        scan_msg = self.create_scan_message()
        self.scan_pub.publish(scan_msg)

        self.counter += 1

    def create_scan_message(self):
        """Create a simulated laser scan message"""
        scan_msg = LaserScan()
        scan_msg.header.stamp = self.get_clock().now().to_msg()
        scan_msg.header.frame_id = 'laser_frame'

        # Set scan parameters
        scan_msg.angle_min = -1.57  # -90 degrees
        scan_msg.angle_max = 1.57   # 90 degrees
        scan_msg.angle_increment = 0.0174  # 1 degree
        scan_msg.time_increment = 0.0
        scan_msg.scan_time = 0.1
        scan_msg.range_min = 0.05
        scan_msg.range_max = 10.0

        # Create simulated ranges
        num_scans = int((scan_msg.angle_max - scan_msg.angle_min) / scan_msg.angle_increment) + 1
        scan_msg.ranges = [5.0 + 0.1 * self.counter * math.sin(i * scan_msg.angle_increment)
                          for i in range(num_scans)]

        return scan_msg


def main(args=None):
    rclpy.init(args=args)
    node = PublisherNode()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        node.get_logger().info('Shutting down publisher node...')
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
```

#### Subscriber Implementation
```python
#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, ReliabilityPolicy, DurabilityPolicy, HistoryPolicy
from std_msgs.msg import String, Float32
from sensor_msgs.msg import LaserScan
from geometry_msgs.msg import Twist
import math


class SubscriberNode(Node):
    def __init__(self):
        super().__init__('subscriber_node')

        # Define QoS profiles
        self.reliable_qos = QoSProfile(
            reliability=ReliabilityPolicy.RELIABLE,
            durability=DurabilityPolicy.VOLATILE,
            history=HistoryPolicy.KEEP_LAST,
            depth=10
        )

        self.best_effort_qos = QoSProfile(
            reliability=ReliabilityPolicy.BEST_EFFORT,
            durability=DurabilityPolicy.VOLATILE,
            history=HistoryPolicy.KEEP_LAST,
            depth=1
        )

        # Create subscribers
        self.status_sub = self.create_subscription(
            String,
            'robot_status',
            self.status_callback,
            self.reliable_qos
        )

        self.sensor_sub = self.create_subscription(
            Float32,
            'sensor_value',
            self.sensor_callback,
            self.best_effort_qos
        )

        self.scan_sub = self.create_subscription(
            LaserScan,
            'scan',
            self.scan_callback,
            self.best_effort_qos
        )

        # Initialize data storage
        self.latest_status = None
        self.latest_sensor = None
        self.latest_scan = None

        # Initialize statistics
        self.status_count = 0
        self.sensor_count = 0
        self.scan_count = 0

        self.get_logger().info('Subscriber node initialized')

    def status_callback(self, msg):
        """Process status messages"""
        self.latest_status = msg.data
        self.status_count += 1

        # Log every 10th message to avoid spam
        if self.status_count % 10 == 0:
            self.get_logger().info(f'Status: {msg.data} (#{self.status_count})')

    def sensor_callback(self, msg):
        """Process sensor value messages"""
        self.latest_sensor = msg.data
        self.sensor_count += 1

        # Log every 20th message to avoid spam
        if self.sensor_count % 20 == 0:
            self.get_logger().info(f'Sensor: {msg.data:.2f} (#{self.sensor_count})')

    def scan_callback(self, msg):
        """Process laser scan messages"""
        self.latest_scan = msg
        self.scan_count += 1

        # Analyze scan data
        if len(msg.ranges) > 0:
            valid_ranges = [r for r in msg.ranges if not math.isnan(r) and not math.isinf(r)]
            if valid_ranges:
                min_range = min(valid_ranges)
                max_range = max(valid_ranges)

                # Log every 5th message to avoid spam
                if self.scan_count % 5 == 0:
                    self.get_logger().info(
                        f'Scan: {len(valid_ranges)} valid ranges, '
                        f'min: {min_range:.2f}m, max: {max_range:.2f}m (#{self.scan_count})'
                    )

    def get_statistics(self):
        """Get current subscription statistics"""
        return {
            'status_messages': self.status_count,
            'sensor_messages': self.sensor_count,
            'scan_messages': self.scan_count
        }


def main(args=None):
    rclpy.init(args=args)
    node = SubscriberNode()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        stats = node.get_statistics()
        node.get_logger().info(f'Shutting down. Statistics: {stats}')
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
```

### Service Implementation Patterns

#### Service Server Implementation
```python
#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from std_srvs.srv import SetBool, Trigger
from example_interfaces.srv import AddTwoInts
import time
import threading
from concurrent.futures import ThreadPoolExecutor


class ServiceServerNode(Node):
    def __init__(self):
        super().__init__('service_server_node')

        # Create services
        self.bool_service = self.create_service(
            SetBool,
            'toggle_feature',
            self.toggle_feature_callback
        )

        self.trigger_service = self.create_service(
            Trigger,
            'perform_action',
            self.perform_action_callback
        )

        self.math_service = self.create_service(
            AddTwoInts,
            'add_two_ints',
            self.add_two_ints_callback
        )

        # Initialize state
        self.feature_enabled = False
        self.action_count = 0

        # Create thread pool for long-running operations
        self.executor = ThreadPoolExecutor(max_workers=3)

        self.get_logger().info('Service server node initialized')

    def toggle_feature_callback(self, request, response):
        """Toggle a feature on/off"""
        self.feature_enabled = request.data
        status = "enabled" if self.feature_enabled else "disabled"

        self.get_logger().info(f'Feature {status}')

        response.success = True
        response.message = f'Feature {status} successfully'

        return response

    def perform_action_callback(self, request, response):
        """Perform a long-running action"""
        self.action_count += 1
        self.get_logger().info(f'Performing action #{self.action_count}')

        # Simulate some processing time
        time.sleep(0.5)

        response.success = True
        response.message = f'Action #{self.action_count} completed successfully'

        return response

    def add_two_ints_callback(self, request, response):
        """Add two integers"""
        result = request.a + request.b

        self.get_logger().info(f'Adding {request.a} + {request.b} = {result}')

        response.sum = result

        return response

    def destroy_node(self):
        """Clean up resources"""
        self.executor.shutdown(wait=True)
        super().destroy_node()


def main(args=None):
    rclpy.init(args=args)
    node = ServiceServerNode()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        node.get_logger().info('Shutting down service server node...')
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
```

#### Service Client Implementation
```python
#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from std_srvs.srv import SetBool, Trigger
from example_interfaces.srv import AddTwoInts
import time


class ServiceClientNode(Node):
    def __init__(self):
        super().__init__('service_client_node')

        # Create clients
        self.bool_client = self.create_client(SetBool, 'toggle_feature')
        self.trigger_client = self.create_client(Trigger, 'perform_action')
        self.math_client = self.create_client(AddTwoInts, 'add_two_ints')

        # Wait for services to be available
        while not self.bool_client.wait_for_service(timeout_sec=1.0):
            self.get_logger().info('Waiting for toggle_feature service...')

        while not self.trigger_client.wait_for_service(timeout_sec=1.0):
            self.get_logger().info('Waiting for perform_action service...')

        while not self.math_client.wait_for_service(timeout_sec=1.0):
            self.get_logger().info('Waiting for add_two_ints service...')

        # Timer to make service calls
        self.service_call_timer = self.create_timer(2.0, self.make_service_calls)
        self.call_count = 0

        self.get_logger().info('Service client node initialized')

    def make_service_calls(self):
        """Make various service calls"""
        self.call_count += 1

        # Toggle feature
        bool_request = SetBool.Request()
        bool_request.data = (self.call_count % 2) == 0  # Alternate True/False
        self.bool_client.call_async(bool_request).add_done_callback(self.bool_response_callback)

        # Perform action
        trigger_request = Trigger.Request()
        self.trigger_client.call_async(trigger_request).add_done_callback(self.trigger_response_callback)

        # Add numbers
        if self.call_count > 1:  # Avoid calling on first iteration
            math_request = AddTwoInts.Request()
            math_request.a = self.call_count
            math_request.b = self.call_count * 2
            self.math_client.call_async(math_request).add_done_callback(self.math_response_callback)

    def bool_response_callback(self, future):
        """Handle toggle feature response"""
        try:
            response = future.result()
            self.get_logger().info(f'Bool service response: {response.success}, {response.message}')
        except Exception as e:
            self.get_logger().error(f'Service call failed: {e}')

    def trigger_response_callback(self, future):
        """Handle trigger service response"""
        try:
            response = future.result()
            self.get_logger().info(f'Trigger service response: {response.success}, {response.message}')
        except Exception as e:
            self.get_logger().error(f'Service call failed: {e}')

    def math_response_callback(self, future):
        """Handle math service response"""
        try:
            response = future.result()
            self.get_logger().info(f'Math service response: {response.sum}')
        except Exception as e:
            self.get_logger().error(f'Service call failed: {e}')


def main(args=None):
    rclpy.init(args=args)
    node = ServiceClientNode()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        node.get_logger().info('Shutting down service client node...')
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
```

### Action Implementation Patterns

#### Action Server Implementation
```python
#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from rclpy.action import ActionServer, GoalResponse, CancelResponse
from example_interfaces.action import Fibonacci
import time
import threading


class ActionServerNode(Node):
    def __init__(self):
        super().__init__('action_server_node')

        # Create action server
        self.action_server = ActionServer(
            self,
            Fibonacci,
            'fibonacci_action',
            self.execute_callback,
            goal_callback=self.goal_callback,
            cancel_callback=self.cancel_callback
        )

        self.get_logger().info('Action server node initialized')

    def goal_callback(self, goal_request):
        """Accept or reject goal"""
        self.get_logger().info(f'Received goal request with order: {goal_request.order}')

        # Accept all goals for this example
        return GoalResponse.ACCEPT

    def cancel_callback(self, goal_handle):
        """Accept or reject cancel request"""
        self.get_logger().info('Received cancel request')
        return CancelResponse.ACCEPT

    def execute_callback(self, goal_handle):
        """Execute the goal"""
        self.get_logger().info('Executing goal...')

        # Initialize feedback
        feedback_msg = Fibonacci.Feedback()
        feedback_msg.sequence = [0, 1]

        # Initialize result
        result = Fibonacci.Result()
        result.sequence = []

        # Execute the goal with cancellation checking
        for i in range(1, goal_handle.request.order):
            # Check if the goal was canceled
            if goal_handle.is_cancel_requested:
                goal_handle.canceled()
                self.get_logger().info('Goal canceled')
                result.sequence = feedback_msg.sequence
                return result

            # Calculate next Fibonacci number
            next_num = feedback_msg.sequence[-1] + feedback_msg.sequence[-2]
            feedback_msg.sequence.append(next_num)

            # Publish feedback
            goal_handle.publish_feedback(feedback_msg)
            self.get_logger().info(f'Feedback: {feedback_msg.sequence}')

            # Simulate processing time
            time.sleep(0.5)

        # Check if goal was canceled during execution
        if goal_handle.is_cancel_requested:
            goal_handle.canceled()
            self.get_logger().info('Goal canceled during execution')
            result.sequence = feedback_msg.sequence
            return result

        # Succeeded
        goal_handle.succeed()
        result.sequence = feedback_msg.sequence
        self.get_logger().info(f'Result: {result.sequence}')
        return result


def main(args=None):
    rclpy.init(args=args)
    node = ActionServerNode()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        node.get_logger().info('Shutting down action server node...')
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
```

### Parameter Implementation Patterns

#### Parameter Management
```python
#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from rcl_interfaces.msg import ParameterDescriptor, FloatingPointRange, IntegerRange
from std_msgs.msg import Float32
import math


class ParameterNode(Node):
    def __init__(self):
        super().__init__('parameter_node')

        # Declare parameters with descriptors
        self.declare_parameter_with_descriptor()

        # Get parameter values
        self.update_parameter_values()

        # Create publisher for parameter-dependent output
        self.output_pub = self.create_publisher(Float32, 'parameter_output', 10)

        # Timer for parameter-dependent operation
        self.param_timer = self.create_timer(0.1, self.parameter_dependent_operation)

        # Add parameter callback
        self.add_on_set_parameters_callback(self.parameter_callback)

        self.get_logger().info('Parameter node initialized')

    def declare_parameter_with_descriptor(self):
        """Declare parameters with validation descriptors"""
        # Velocity parameter with range validation
        vel_descriptor = ParameterDescriptor(
            description='Maximum linear velocity of the robot',
            floating_point_range=[FloatingPointRange(from_value=0.0, to_value=5.0, step=0.1)]
        )
        self.declare_parameter('max_linear_velocity', 1.0, vel_descriptor)

        # Safety distance parameter
        dist_descriptor = ParameterDescriptor(
            description='Safety distance threshold in meters',
            floating_point_range=[FloatingPointRange(from_value=0.1, to_value=2.0, step=0.01)]
        )
        self.declare_parameter('safety_distance', 0.5, dist_descriptor)

        # Control frequency parameter
        freq_descriptor = ParameterDescriptor(
            description='Control loop frequency in Hz',
            integer_range=[IntegerRange(from_value=10, to_value=1000, step=1)]
        )
        self.declare_parameter('control_frequency', 50, freq_descriptor)

        # Enable/disable parameter
        enable_descriptor = ParameterDescriptor(
            description='Enable parameter-dependent functionality',
            type=ParameterType.PARAMETER_BOOL
        )
        self.declare_parameter('enable_feature', True, enable_descriptor)

    def update_parameter_values(self):
        """Update local values from parameters"""
        self.max_vel = self.get_parameter('max_linear_velocity').value
        self.safety_dist = self.get_parameter('safety_distance').value
        self.ctrl_freq = self.get_parameter('control_frequency').value
        self.feature_enabled = self.get_parameter('enable_feature').value

    def parameter_callback(self, params):
        """Validate and apply parameter changes"""
        from rcl_interfaces.msg import SetParametersResult

        for param in params:
            if param.name == 'max_linear_velocity':
                if param.value < 0.0 or param.value > 5.0:
                    return SetParametersResult(successful=False, reason='Velocity out of range')
            elif param.name == 'safety_distance':
                if param.value < 0.1 or param.value > 2.0:
                    return SetParametersResult(successful=False, reason='Safety distance out of range')
            elif param.name == 'control_frequency':
                if param.value < 10 or param.value > 1000:
                    return SetParametersResult(successful=False, reason='Control frequency out of range')

        # Update local values after validation
        self.update_parameter_values()

        # Log parameter changes
        for param in params:
            self.get_logger().info(f'Parameter {param.name} changed to {param.value}')

        return SetParametersResult(successful=True)

    def parameter_dependent_operation(self):
        """Operation that depends on parameter values"""
        if not self.feature_enabled:
            return

        # Create output based on parameters
        output_msg = Float32()
        # Example: output is based on max velocity and current time
        current_time = self.get_clock().now().nanoseconds / 1e9
        output_msg.data = self.max_vel * math.sin(current_time)  # Oscillating value based on max velocity

        self.output_pub.publish(output_msg)

        # Log parameter values periodically
        if int(current_time) % 5 == 0:  # Every 5 seconds
            self.get_logger().info(
                f'Params: vel={self.max_vel}, dist={self.safety_dist}, '
                f'freq={self.ctrl_freq}, enabled={self.feature_enabled}'
            )


def main(args=None):
    rclpy.init(args=args)
    node = ParameterNode()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        node.get_logger().info('Shutting down parameter node...')
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
```

These implementation details provide practical examples of how to implement different ROS 2 communication patterns, showing best practices for nodes, topics, services, actions, and parameters. Each pattern includes proper error handling, QoS configuration, and follows ROS 2 best practices for distributed robotic systems.