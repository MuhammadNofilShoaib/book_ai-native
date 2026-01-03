# Implementation Details

## Implementing ROS 2 Architecture Components

### Node Implementation

#### Basic Node Structure
```python
#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from std_msgs.msg import String
from std_msgs.msg import Header
from geometry_msgs.msg import Twist
from sensor_msgs.msg import LaserScan
from rclpy.qos import QoSProfile, ReliabilityPolicy, DurabilityPolicy

class BasicROS2Node(Node):
    def __init__(self):
        # Initialize the node with a name
        super().__init__('basic_ros2_node')

        # Create a QoS profile for publisher/subscriber
        qos_profile = QoSProfile(
            depth=10,
            reliability=ReliabilityPolicy.RELIABLE,
            durability=DurabilityProfessional.VOLATILE
        )

        # Create publisher
        self.publisher = self.create_publisher(
            String,
            'topic_name',
            qos_profile
        )

        # Create subscriber
        self.subscriber = self.create_subscription(
            String,
            'input_topic',
            self.subscription_callback,
            qos_profile
        )

        # Create timer for periodic publishing
        self.timer = self.create_timer(0.5, self.timer_callback)  # 2Hz

        # Initialize node-specific variables
        self.counter = 0
        self.get_logger().info('Basic ROS2 Node initialized')

    def subscription_callback(self, msg):
        """Callback for incoming messages"""
        self.get_logger().info(f'Received: {msg.data}')
        # Process the message and potentially publish a response
        response_msg = String()
        response_msg.data = f'Echo: {msg.data}'
        self.publisher.publish(response_msg)

    def timer_callback(self):
        """Timer callback for periodic tasks"""
        msg = String()
        msg.data = f'Hello World {self.counter}'
        self.publisher.publish(msg)
        self.counter += 1

def main(args=None):
    rclpy.init(args=args)

    node = BasicROS2Node()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        node.get_logger().info('Shutting down node...')
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
```

#### Advanced Node with Parameters and Services
```python
#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from rclpy.parameter import Parameter
from std_srvs.srv import SetBool
from geometry_msgs.msg import Twist
from sensor_msgs.msg import LaserScan
import math

class AdvancedROS2Node(Node):
    def __init__(self):
        super().__init__('advanced_ros2_node')

        # Declare parameters with defaults
        self.declare_parameter('max_linear_velocity', 0.5)
        self.declare_parameter('max_angular_velocity', 1.0)
        self.declare_parameter('safety_distance', 0.5)
        self.declare_parameter('robot_radius', 0.3)

        # Get parameter values
        self.max_linear_vel = self.get_parameter('max_linear_velocity').value
        self.max_angular_vel = self.get_parameter('max_angular_velocity').value
        self.safety_distance = self.get_parameter('safety_distance').value
        self.robot_radius = self.get_parameter('robot_radius').value

        # Publishers and subscribers
        self.cmd_pub = self.create_publisher(Twist, 'cmd_vel', 10)
        self.scan_sub = self.create_subscription(
            LaserScan, 'scan', self.scan_callback, 10)

        # Services
        self.service = self.create_service(
            SetBool, 'toggle_safety', self.toggle_safety_callback)

        # Timers
        self.control_timer = self.create_timer(0.1, self.control_loop)  # 10Hz
        self.param_change_timer = self.create_timer(1.0, self.check_param_changes)  # 1Hz

        # Node state
        self.scan_data = None
        self.safety_enabled = True
        self.last_param_values = {
            'max_linear_velocity': self.max_linear_vel,
            'max_angular_velocity': self.max_angular_vel
        }

        self.get_logger().info('Advanced ROS2 Node initialized with parameters')

    def scan_callback(self, msg):
        """Process laser scan data"""
        self.scan_data = msg

    def control_loop(self):
        """Main control loop with safety checks"""
        if not self.scan_data or not self.safety_enabled:
            return

        # Check for obstacles
        if self.is_obstacle_ahead():
            # Emergency stop
            stop_cmd = Twist()
            self.cmd_pub.publish(stop_cmd)
            self.get_logger().warn('Obstacle detected! Emergency stop.')
            return

        # Normal control command
        cmd = Twist()
        cmd.linear.x = self.max_linear_vel * 0.5  # Move forward at half speed
        cmd.angular.z = 0.0  # No rotation
        self.cmd_pub.publish(cmd)

    def is_obstacle_ahead(self):
        """Check if there's an obstacle in front of the robot"""
        if not self.scan_data:
            return False

        # Check the front sector of the scan
        front_sector_start = len(self.scan_data.ranges) // 2 - 10
        front_sector_end = len(self.scan_data.ranges) // 2 + 10

        for i in range(front_sector_start, front_sector_end):
            if i >= 0 and i < len(self.scan_data.ranges):
                distance = self.scan_data.ranges[i]
                if not math.isnan(distance) and distance < (self.safety_distance + self.robot_radius):
                    return True

        return False

    def toggle_safety_callback(self, request, response):
        """Service callback to toggle safety system"""
        self.safety_enabled = request.data
        response.success = True
        response.message = f'Safety system {"enabled" if self.safety_enabled else "disabled"}'
        self.get_logger().info(response.message)
        return response

    def check_param_changes(self):
        """Check for parameter changes and update accordingly"""
        new_max_lin_vel = self.get_parameter('max_linear_velocity').value
        new_max_ang_vel = self.get_parameter('max_angular_velocity').value

        if (new_max_lin_vel != self.last_param_values['max_linear_velocity'] or
            new_max_ang_vel != self.last_param_values['max_angular_velocity']):

            self.max_linear_vel = new_max_lin_vel
            self.max_angular_vel = new_max_ang_vel

            self.last_param_values['max_linear_velocity'] = new_max_lin_vel
            self.last_param_values['max_angular_velocity'] = new_max_ang_vel

            self.get_logger().info(
                f'Parameters updated: max_lin_vel={self.max_linear_vel}, '
                f'max_ang_vel={self.max_angular_vel}')

def main(args=None):
    rclpy.init(args=args)

    node = AdvancedROS2Node()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        node.get_logger().info('Shutting down advanced node...')
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
```

### Quality of Service (QoS) Implementation

#### QoS Profile Configuration
```python
#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from rclpy.qos import (
    QoSProfile,
    ReliabilityPolicy,
    DurabilityPolicy,
    HistoryPolicy,
    LivelinessPolicy
)
from std_msgs.msg import String

class QoSNode(Node):
    def __init__(self):
        super().__init__('qos_node')

        # Different QoS profiles for different use cases

        # Reliable communication for critical data
        reliable_qos = QoSProfile(
            reliability=ReliabilityPolicy.RELIABLE,
            durability=DurabilityPolicy.VOLATILE,
            history=HistoryPolicy.KEEP_LAST,
            depth=10
        )

        # Best-effort for high-frequency sensor data
        sensor_qos = QoSProfile(
            reliability=ReliabilityPolicy.BEST_EFFORT,
            durability=DurabilityPolicy.VOLATILE,
            history=HistoryPolicy.KEEP_LAST,
            depth=1  # Only keep latest for high-frequency data
        )

        # Transient local for configuration data
        config_qos = QoSProfile(
            reliability=ReliabilityPolicy.RELIABLE,
            durability=DurabilityPolicy.TRANSIENT_LOCAL,
            history=HistoryPolicy.KEEP_ALL
        )

        # Publishers with different QoS
        self.critical_pub = self.create_publisher(String, 'critical_data', reliable_qos)
        self.sensor_pub = self.create_publisher(String, 'sensor_data', sensor_qos)
        self.config_pub = self.create_publisher(String, 'config_data', config_qos)

        # Subscribers with matching QoS
        self.critical_sub = self.create_subscription(
            String, 'critical_data', self.critical_callback, reliable_qos)
        self.sensor_sub = self.create_subscription(
            String, 'sensor_data', self.sensor_callback, sensor_qos)
        self.config_sub = self.create_subscription(
            String, 'config_data', self.config_callback, config_qos)

        # Timer to publish data
        self.timer = self.create_timer(1.0, self.publish_data)

    def publish_data(self):
        """Publish data with appropriate QoS"""
        # Publish critical data (reliable)
        critical_msg = String()
        critical_msg.data = 'Critical data update'
        self.critical_pub.publish(critical_msg)

        # Publish sensor data (best-effort)
        sensor_msg = String()
        sensor_msg.data = 'Sensor data stream'
        self.sensor_pub.publish(sensor_msg)

        # Publish configuration (transient local)
        config_msg = String()
        config_msg.data = 'Configuration parameter'
        self.config_pub.publish(config_msg)

    def critical_callback(self, msg):
        self.get_logger().info(f'Critical: {msg.data}')

    def sensor_callback(self, msg):
        self.get_logger().info(f'Sensor: {msg.data}')

    def config_callback(self, msg):
        self.get_logger().info(f'Config: {msg.data}')

def main(args=None):
    rclpy.init(args=args)
    node = QoSNode()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
```

### Service Implementation

#### Service Server and Client
```python
#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from rclpy.callback_groups import MutuallyExclusiveCallbackGroup
from rclpy.executors import MultiThreadedExecutor
import time
from example_interfaces.srv import AddTwoInts

class ServiceServerNode(Node):
    def __init__(self):
        super().__init__('service_server_node')

        # Create service with callback group for concurrency
        self.service = self.create_service(
            AddTwoInts,
            'add_two_ints',
            self.add_two_ints_callback,
            callback_group=MutuallyExclusiveCallbackGroup())

    def add_two_ints_callback(self, request, response):
        """Service callback that adds two integers"""
        self.get_logger().info(f'Calculating: {request.a} + {request.b}')

        # Simulate some processing time
        time.sleep(0.1)

        response.sum = request.a + request.b
        self.get_logger().info(f'Result: {response.sum}')

        return response

class ServiceClientNode(Node):
    def __init__(self):
        super().__init__('service_client_node')

        # Create client
        self.client = self.create_client(AddTwoInts, 'add_two_ints')

        # Wait for service to be available
        while not self.client.wait_for_service(timeout_sec=1.0):
            self.get_logger().info('Service not available, waiting again...')

        # Timer to make requests periodically
        self.timer = self.create_timer(2.0, self.send_request)
        self.request_sent = False

    def send_request(self):
        """Send a request to the service"""
        request = AddTwoInts.Request()
        request.a = 42
        request.b = 24

        self.future = self.client.call_async(request)
        self.future.add_done_callback(self.response_callback)
        self.get_logger().info(f'Sent request: {request.a} + {request.b}')

    def response_callback(self, future):
        """Handle service response"""
        try:
            response = future.result()
            self.get_logger().info(f'Received response: {response.sum}')
        except Exception as e:
            self.get_logger().error(f'Service call failed: {e}')

def main(args=None):
    rclpy.init(args=args)

    # Create both nodes
    server_node = ServiceServerNode()
    client_node = ServiceClientNode()

    # Use multi-threaded executor to handle both nodes
    executor = MultiThreadedExecutor(num_threads=2)
    executor.add_node(server_node)
    executor.add_node(client_node)

    try:
        executor.spin()
    except KeyboardInterrupt:
        pass
    finally:
        server_node.destroy_node()
        client_node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
```

### Action Implementation

#### Action Server and Client
```python
#!/usr/bin/env python3

import rclpy
from rclpy.action import ActionServer, CancelResponse, GoalResponse
from rclpy.node import Node
from rclpy.callback_groups import ReentrantCallbackGroup
from rclpy.executors import MultiThreadedExecutor
import time
from example_interfaces.action import Fibonacci

class FibonacciActionServer(Node):
    def __init__(self):
        super().__init__('fibonacci_action_server')

        # Create action server with reentrant callback group
        self._action_server = ActionServer(
            self,
            Fibonacci,
            'fibonacci',
            execute_callback=self.execute_callback,
            callback_group=ReentrantCallbackGroup(),
            goal_callback=self.goal_callback,
            cancel_callback=self.cancel_callback)

    def destroy(self):
        self._action_server.destroy()
        super().destroy_node()

    def goal_callback(self, goal_request):
        """Accept or reject a client request to begin an action"""
        self.get_logger().info('Received goal request')
        return GoalResponse.ACCEPT

    def cancel_callback(self, goal_handle):
        """Accept or reject a client request to cancel an action"""
        self.get_logger().info('Received cancel request')
        return CancelResponse.ACCEPT

    async def execute_callback(self, goal_handle):
        """Execute the goal."""
        self.get_logger().info('Executing goal...')

        # Notify that the goal is executing
        feedback_msg = Fibonacci.Feedback()
        feedback_msg.sequence = [0, 1]

        # Send initial feedback
        goal_handle.publish_feedback(feedback_msg)

        # Simulate processing
        for i in range(1, goal_handle.request.order):
            # Check if the goal was canceled
            if goal_handle.is_cancel_requested:
                goal_handle.canceled()
                self.get_logger().info('Goal canceled')
                return Fibonacci.Result()

            # Calculate next Fibonacci number
            if len(feedback_msg.sequence) >= 2:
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
            self.get_logger().info('Goal canceled')
            return Fibonacci.Result()

        # Succeeded
        goal_handle.succeed()
        result = Fibonacci.Result()
        result.sequence = feedback_msg.sequence
        self.get_logger().info(f'Result: {result.sequence}')
        return result

class FibonacciActionClient(Node):
    def __init__(self):
        super().__init__('fibonacci_action_client')
        self._action_client = ActionClient(
            self, Fibonacci, 'fibonacci')

    def send_goal(self, order):
        """Send goal to action server"""
        self.get_logger().info('Waiting for action server...')
        self._action_client.wait_for_server()

        goal_msg = Fibonacci.Goal()
        goal_msg.order = order

        self.get_logger().info(f'Sending goal with order: {order}')

        # Send goal and register callbacks
        self._send_goal_future = self._action_client.send_goal_async(
            goal_msg,
            feedback_callback=self.feedback_callback)

        self._send_goal_future.add_done_callback(self.goal_response_callback)

    def goal_response_callback(self, future):
        """Handle goal response"""
        goal_handle = future.result()
        if not goal_handle.accepted:
            self.get_logger().info('Goal rejected')
            return

        self.get_logger().info('Goal accepted')
        self._get_result_future = goal_handle.get_result_async()
        self._get_result_future.add_done_callback(self.get_result_callback)

    def feedback_callback(self, feedback_msg):
        """Handle feedback"""
        feedback = feedback_msg.feedback
        self.get_logger().info(f'Received feedback: {feedback.sequence}')

    def get_result_callback(self, future):
        """Handle result"""
        result = future.result().result
        self.get_logger().info(f'Result: {result.sequence}')
        rclpy.shutdown()

def main(args=None):
    rclpy.init(args=args)

    action_server = FibonacciActionServer()
    action_client = FibonacciActionClient()

    # Use multi-threaded executor to handle both nodes
    executor = MultiThreadedExecutor(num_threads=2)
    executor.add_node(action_server)
    executor.add_node(action_client)

    # Send a goal after a brief delay
    def send_goal_later():
        time.sleep(2)  # Wait for server to be ready
        action_client.send_goal(10)

    # Schedule goal sending
    timer = action_server.create_timer(0.1, send_goal_later)

    try:
        executor.spin()
    except KeyboardInterrupt:
        pass
    finally:
        action_server.destroy()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
```

### Parameter Implementation

#### Parameter Handling with Validation
```python
#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from rcl_interfaces.msg import ParameterDescriptor, FloatingPointRange, IntegerRange
from rcl_interfaces.srv import SetParameters
import json

class ParameterNode(Node):
    def __init__(self):
        super().__init__('parameter_node')

        # Declare parameters with descriptors and validators
        # Robot velocity limits
        vel_descriptor = ParameterDescriptor(
            description='Maximum linear velocity of the robot',
            floating_point_range=[FloatingPointRange(from_value=0.0, to_value=5.0, step=0.1)]
        )
        self.declare_parameter('max_linear_velocity', 1.0, vel_descriptor)

        # Robot dimensions
        dim_descriptor = ParameterDescriptor(
            description='Radius of the robot in meters',
            floating_point_range=[FloatingPointRange(from_value=0.1, to_value=2.0, step=0.01)]
        )
        self.declare_parameter('robot_radius', 0.3, dim_descriptor)

        # Control loop frequency
        freq_descriptor = ParameterDescriptor(
            description='Control loop frequency in Hz',
            integer_range=[IntegerRange(from_value=10, to_value=1000, step=1)]
        )
        self.declare_parameter('control_frequency', 50, freq_descriptor)

        # Boolean parameter for safety
        safety_descriptor = ParameterDescriptor(
            description='Enable safety checks',
            type=ParameterType.PARAMETER_BOOL
        )
        self.declare_parameter('enable_safety', True, safety_descriptor)

        # Get parameter values
        self.max_vel = self.get_parameter('max_linear_velocity').value
        self.robot_radius = self.get_parameter('robot_radius').value
        self.control_freq = self.get_parameter('control_frequency').value
        self.enable_safety = self.get_parameter('enable_safety').value

        # Timer for parameter monitoring
        self.param_monitor_timer = self.create_timer(1.0, self.monitor_parameters)

        # Service to get all parameters
        self.get_parameters_service = self.create_service(
            GetParameters, 'get_all_parameters', self.get_all_parameters_callback)

        # Parameter change callback
        self.add_on_set_parameters_callback(self.parameters_callback)

        self.get_logger().info('Parameter node initialized')

    def parameters_callback(self, params):
        """Validate and accept/reject parameter changes"""
        for param in params:
            if param.name == 'max_linear_velocity':
                if param.value < 0.0 or param.value > 5.0:
                    return SetParametersResult(successful=False, reason='Velocity out of range')
            elif param.name == 'robot_radius':
                if param.value < 0.1 or param.value > 2.0:
                    return SetParametersResult(successful=False, reason='Robot radius out of range')
            elif param.name == 'control_frequency':
                if param.value < 10 or param.value > 1000:
                    return SetParametersResult(successful=False, reason='Frequency out of range')

        # Update local values
        if hasattr(self, 'max_vel'):
            self.max_vel = self.get_parameter('max_linear_velocity').value
        if hasattr(self, 'robot_radius'):
            self.robot_radius = self.get_parameter('robot_radius').value
        if hasattr(self, 'control_freq'):
            self.control_freq = self.get_parameter('control_frequency').value
        if hasattr(self, 'enable_safety'):
            self.enable_safety = self.get_parameter('enable_safety').value

        return SetParametersResult(successful=True)

    def monitor_parameters(self):
        """Monitor and log parameter changes"""
        current_max_vel = self.get_parameter('max_linear_velocity').value
        current_robot_radius = self.get_parameter('robot_radius').value
        current_enable_safety = self.get_parameter('enable_safety').value

        if current_max_vel != self.max_vel:
            self.get_logger().info(f'Max velocity changed: {self.max_vel} -> {current_max_vel}')
            self.max_vel = current_max_vel

        if current_robot_radius != self.robot_radius:
            self.get_logger().info(f'Robot radius changed: {self.robot_radius} -> {current_robot_radius}')
            self.robot_radius = current_robot_radius

        if current_enable_safety != self.enable_safety:
            self.get_logger().info(f'Safety enabled changed: {self.enable_safety} -> {current_enable_safety}')
            self.enable_safety = current_enable_safety

    def get_all_parameters_callback(self, request, response):
        """Service callback to return all parameters"""
        # Get all declared parameters
        all_params = self._parameters
        param_dict = {}

        for name, param in all_params.items():
            param_dict[name] = param.value

        response.values = [str(param_dict)]
        return response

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

### Launch File Implementation

#### Complex Launch Configuration
```python
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, RegisterEventHandler
from launch.conditions import IfCondition
from launch.event_handlers import OnProcessStart, OnProcessIO
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare
from launch.actions import TimerAction
from ament_index_python.packages import get_package_share_directory
import os

def generate_launch_description():
    # Declare launch arguments
    use_sim_time = LaunchConfiguration('use_sim_time', default='false')
    robot_namespace = LaunchConfiguration('robot_namespace', default='robot1')
    config_file = LaunchConfiguration('config_file')

    # Declare arguments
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

    declare_config_file_arg = DeclareLaunchArgument(
        'config_file',
        default_value=os.path.join(get_package_share_directory('my_robot_pkg'), 'config', 'robot_config.yaml'),
        description='Configuration file path'
    )

    # Robot controller node
    robot_controller_node = Node(
        package='my_robot_pkg',
        executable='robot_controller',
        name='robot_controller',
        namespace=robot_namespace,
        parameters=[
            config_file,
            {'use_sim_time': use_sim_time},
            {'robot_namespace': robot_namespace}
        ],
        remappings=[
            ('cmd_vel', 'cmd_vel'),
            ('odom', 'odom'),
            ('scan', 'scan')
        ],
        output='screen'
    )

    # Sensor processing node
    sensor_processor_node = Node(
        package='my_robot_pkg',
        executable='sensor_processor',
        name='sensor_processor',
        namespace=robot_namespace,
        parameters=[
            config_file,
            {'use_sim_time': use_sim_time}
        ],
        output='screen'
    )

    # Navigation node (only if enabled)
    navigation_node = Node(
        package='nav2_bringup',
        executable='nav2_launch',
        name='navigation',
        namespace=robot_namespace,
        parameters=[
            config_file,
            {'use_sim_time': use_sim_time}
        ],
        output='screen'
    )

    # Launch description
    ld = LaunchDescription()

    # Add arguments
    ld.add_action(declare_use_sim_time_arg)
    ld.add_action(declare_robot_namespace_arg)
    ld.add_action(declare_config_file_arg)

    # Add nodes
    ld.add_action(robot_controller_node)
    ld.add_action(sensor_processor_node)
    ld.add_action(navigation_node)

    return ld
```

### TF2 Implementation

#### Transform Publisher and Listener
```python
#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from tf2_ros import TransformBroadcaster, TransformListener, Buffer
from tf2_ros.static_transform_broadcaster import StaticTransformBroadcaster
from geometry_msgs.msg import TransformStamped, PointStamped
from sensor_msgs.msg import LaserScan
import tf_transformations
import math

class TFNode(Node):
    def __init__(self):
        super().__init__('tf_node')

        # Create transform broadcaster
        self.tf_broadcaster = TransformBroadcaster(self)
        self.static_tf_broadcaster = StaticTransformBroadcaster(self)

        # Create transform buffer and listener
        self.tf_buffer = Buffer()
        self.tf_listener = TransformListener(self.tf_buffer, self)

        # Publisher for transformed coordinates
        self.transformed_point_pub = self.create_publisher(PointStamped, 'transformed_point', 10)
        self.scan_sub = self.create_subscription(LaserScan, 'scan', self.scan_callback, 10)

        # Timer for broadcasting transforms
        self.broadcast_timer = self.create_timer(0.05, self.broadcast_transforms)  # 20Hz

        # Broadcast static transforms once
        self.broadcast_static_transforms()

        self.get_logger().info('TF Node initialized')

    def broadcast_static_transforms(self):
        """Broadcast static transforms (these don't change)"""
        # Example: Static transform from base_link to laser
        static_transform = TransformStamped()
        static_transform.header.stamp = self.get_clock().now().to_msg()
        static_transform.header.frame_id = 'base_link'
        static_transform.child_frame_id = 'laser_frame'

        # Set translation (10cm forward, 5cm up)
        static_transform.transform.translation.x = 0.1
        static_transform.transform.translation.y = 0.0
        static_transform.transform.translation.z = 0.05

        # Set rotation (no rotation in this example)
        quat = tf_transformations.quaternion_from_euler(0, 0, 0)
        static_transform.transform.rotation.x = quat[0]
        static_transform.transform.rotation.y = quat[1]
        static_transform.transform.rotation.z = quat[2]
        static_transform.transform.rotation.w = quat[3]

        # Broadcast the static transform
        self.static_tf_broadcaster.sendTransform(static_transform)

    def broadcast_transforms(self):
        """Broadcast dynamic transforms (these change over time)"""
        # Example: Robot moving in a circle
        current_time = self.get_clock().now()
        t = current_time.nanoseconds / 1e9  # time in seconds

        # Create a moving transform (robot moving in a circle)
        transform = TransformStamped()
        transform.header.stamp = current_time.to_msg()
        transform.header.frame_id = 'map'
        transform.child_frame_id = 'base_link'

        # Calculate circular motion
        radius = 2.0
        transform.transform.translation.x = radius * math.cos(t * 0.5)
        transform.transform.translation.y = radius * math.sin(t * 0.5)
        transform.transform.translation.z = 0.0

        # Set rotation based on direction of movement
        yaw = t * 0.5  # Heading direction
        quat = tf_transformations.quaternion_from_euler(0, 0, yaw)
        transform.transform.rotation.x = quat[0]
        transform.transform.rotation.y = quat[1]
        transform.transform.rotation.z = quat[2]
        transform.transform.rotation.w = quat[3]

        # Broadcast the transform
        self.tf_broadcaster.sendTransform(transform)

    def scan_callback(self, msg):
        """Process laser scan and transform to different frame"""
        try:
            # Look up transform from laser_frame to base_link
            transform = self.tf_buffer.lookup_transform(
                'base_link',  # Target frame
                'laser_frame',  # Source frame
                rclpy.time.Time())  # Latest available time

            # Example: Transform the first laser reading to base_link frame
            if len(msg.ranges) > 0 and not math.isnan(msg.ranges[0]):
                # Create a point in laser frame
                point_laser = PointStamped()
                point_laser.header = msg.header
                point_laser.point.x = msg.ranges[0]  # Range in x-direction
                point_laser.point.y = 0.0  # No y-component
                point_laser.point.z = 0.0  # No z-component

                # Transform the point to base_link frame
                point_base = self.tf_buffer.transform(point_laser, 'base_link', timeout=rclpy.duration.Duration(seconds=1.0))

                # Publish the transformed point
                self.transformed_point_pub.publish(point_base)

        except Exception as e:
            self.get_logger().warn(f'Transform lookup failed: {str(e)}')

def main(args=None):
    rclpy.init(args=args)
    node = TFNode()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        node.get_logger().info('Shutting down TF node...')
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
```

These implementation details demonstrate the practical aspects of developing ROS 2 systems with proper architecture, showing how to implement nodes, communication patterns, QoS policies, services, actions, parameters, and transforms in real robotic applications.