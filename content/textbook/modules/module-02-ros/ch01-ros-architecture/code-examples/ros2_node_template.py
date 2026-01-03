#!/usr/bin/env python3
"""
Complete ROS 2 Node Template

This example demonstrates a complete ROS 2 node with all major architectural components:
- Parameters with validation
- Publishers and subscribers with QoS
- Services and actions
- TF2 transforms
- Diagnostics
- Lifecycle management
"""

import rclpy
from rclpy.node import Node
from rclpy.parameter import Parameter
from rclpy.qos import QoSProfile, ReliabilityPolicy, DurabilityPolicy, HistoryPolicy
from rclpy.action import ActionServer, GoalResponse, CancelResponse
from rclpy.callback_groups import MutuallyExclusiveCallbackGroup, ReentrantCallbackGroup
from rclpy.executors import MultiThreadedExecutor

from std_msgs.msg import String, Bool, Header
from sensor_msgs.msg import LaserScan
from geometry_msgs.msg import Twist, PoseStamped, TransformStamped
from nav_msgs.msg import Odometry
from std_srvs.srv import SetBool, Trigger
from example_interfaces.action import Fibonacci

from tf2_ros import TransformBroadcaster
from tf2_ros.buffer import Buffer
from tf2_ros.transform_listener import TransformListener
from tf2_geometry_msgs import do_transform_pose

import math
import time
from enum import Enum
from typing import Dict, List, Optional


class RobotState(Enum):
    IDLE = 0
    NAVIGATING = 1
    MANIPULATING = 2
    EMERGENCY_STOP = 3


class CompleteROS2Node(Node):
    def __init__(self):
        super().__init__('complete_ros2_node')

        # Create callback groups for concurrent processing
        self.reentrant_cb_group = ReentrantCallbackGroup()
        self.exclusive_cb_group = MutuallyExclusiveCallbackGroup()

        # Define QoS profiles for different use cases
        self._define_qos_profiles()

        # Declare and get parameters with validation
        self._declare_parameters()

        # Initialize state
        self.current_state = RobotState.IDLE
        self.scan_data = None
        self.odom_data = None
        self.tf_buffer = Buffer()
        self.tf_broadcaster = TransformBroadcaster(self)

        # Initialize publishers
        self._initialize_publishers()

        # Initialize subscribers
        self._initialize_subscribers()

        # Initialize services
        self._initialize_services()

        # Initialize actions
        self._initialize_actions()

        # Initialize timers
        self._initialize_timers()

        # Initialize diagnostics
        self._initialize_diagnostics()

        # Log initialization
        self.get_logger().info('Complete ROS 2 Node initialized with all components')

    def _define_qos_profiles(self):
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
            depth=1  # Only keep latest for high-frequency data
        )

        # Transient local for configuration data
        self.transient_qos = QoSProfile(
            reliability=ReliabilityPolicy.RELIABLE,
            durability=DurabilityPolicy.TRANSIENT_LOCAL,
            history=HistoryPolicy.KEEP_ALL
        )

    def _declare_parameters(self):
        """Declare parameters with validation"""
        # Declare parameters with default values and descriptions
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

        # Add parameter callback for runtime changes
        self.add_on_set_parameters_callback(self._parameter_callback)

    def _parameter_callback(self, params):
        """Validate and apply parameter changes"""
        from rcl_interfaces.msg import SetParametersResult

        for param in params:
            if param.name == 'max_linear_velocity':
                if param.value < 0.0 or param.value > 5.0:
                    return SetParametersResult(successful=False, reason='Max linear velocity out of range (0-5 m/s)')
            elif param.name == 'max_angular_velocity':
                if param.value < 0.0 or param.value > 2.0:
                    return SetParametersResult(successful=False, reason='Max angular velocity out of range (0-2 rad/s)')
            elif param.name == 'safety_distance':
                if param.value < 0.1 or param.value > 2.0:
                    return SetParametersResult(successful=False, reason='Safety distance out of range (0.1-2.0 m)')

        # Update local values
        self.max_linear_vel = self.get_parameter('max_linear_velocity').value
        self.max_angular_vel = self.get_parameter('max_angular_velocity').value
        self.safety_distance = self.get_parameter('safety_distance').value
        self.robot_radius = self.get_parameter('robot_radius').value
        self.enable_safety = self.get_parameter('enable_safety').value

        # Log parameter changes
        for param in params:
            self.get_logger().info(f'Parameter {param.name} changed to {param.value}')

        return SetParametersResult(successful=True)

    def _initialize_publishers(self):
        """Initialize all publishers"""
        # Command publisher
        self.cmd_vel_pub = self.create_publisher(Twist, 'cmd_vel', self.reliable_qos)

        # Status publisher
        self.status_pub = self.create_publisher(String, 'robot_status', self.reliable_qos)

        # Diagnostic publisher
        self.diag_pub = self.create_publisher(String, 'diagnostics', self.reliable_qos)

        # Transform publisher (handled by TransformBroadcaster)

    def _initialize_subscribers(self):
        """Initialize all subscribers"""
        # Sensor data
        self.scan_sub = self.create_subscription(
            LaserScan,
            'scan',
            self._scan_callback,
            self.best_effort_qos,
            callback_group=self.reentrant_cb_group
        )

        # Odometry data
        self.odom_sub = self.create_subscription(
            Odometry,
            'odom',
            self._odom_callback,
            self.reliable_qos,
            callback_group=self.reentrant_cb_group
        )

    def _initialize_services(self):
        """Initialize all services"""
        # Emergency stop service
        self.emergency_stop_srv = self.create_service(
            SetBool,
            'emergency_stop',
            self._emergency_stop_callback,
            callback_group=self.exclusive_cb_group
        )

        # Reset service
        self.reset_srv = self.create_service(
            Trigger,
            'reset',
            self._reset_callback,
            callback_group=self.exclusive_cb_group
        )

    def _initialize_actions(self):
        """Initialize all actions"""
        # Navigation action server
        self.nav_action_server = ActionServer(
            self,
            Fibonacci,  # Using Fibonacci as example - would be custom navigation action in real system
            'navigate_to_pose',
            self._navigate_to_pose_execute,
            callback_group=self.reentrant_cb_group,
            goal_callback=self._navigate_to_pose_goal_callback,
            cancel_callback=self._navigate_to_pose_cancel_callback
        )

    def _initialize_timers(self):
        """Initialize all timers"""
        # Main control loop timer
        self.control_timer = self.create_timer(
            1.0 / self.control_freq,
            self._control_loop,
            callback_group=self.reentrant_cb_group
        )

        # Diagnostics timer
        self.diag_timer = self.create_timer(
            1.0,  # 1 Hz
            self._diagnostics_loop,
            callback_group=self.exclusive_cb_group
        )

        # Transform broadcast timer
        self.tf_timer = self.create_timer(
            0.05,  # 20 Hz
            self._broadcast_transforms,
            callback_group=self.reentrant_cb_group
        )

    def _initialize_diagnostics(self):
        """Initialize diagnostic variables"""
        self.last_diag_time = self.get_clock().now()
        self.diag_counter = 0

    def _scan_callback(self, msg):
        """Process laser scan data"""
        self.scan_data = msg
        # Log every 100th scan for performance
        if self.diag_counter % 100 == 0:
            self.get_logger().debug(f'Received scan with {len(msg.ranges)} ranges')

    def _odom_callback(self, msg):
        """Process odometry data"""
        self.odom_data = msg

    def _emergency_stop_callback(self, request, response):
        """Handle emergency stop service request"""
        if request.data:
            self.current_state = RobotState.EMERGENCY_STOP
            self.get_logger().warn('EMERGENCY STOP ACTIVATED')
        else:
            self.current_state = RobotState.IDLE
            self.get_logger().info('Emergency stop cleared')

        response.success = True
        response.message = f'Emergency stop {"activated" if request.data else "cleared"}'
        return response

    def _reset_callback(self, request, response):
        """Handle reset service request"""
        self.current_state = RobotState.IDLE
        self.get_logger().info('System reset to IDLE state')

        response.success = True
        response.message = 'System reset successfully'
        return response

    def _navigate_to_pose_goal_callback(self, goal_request):
        """Accept or reject navigation goal"""
        self.get_logger().info(f'Received navigation goal request')

        # Accept all goals for this example
        # In real system, you might reject based on current state
        if self.current_state == RobotState.EMERGENCY_STOP:
            self.get_logger().warn('Rejecting goal due to emergency stop state')
            return GoalResponse.REJECT

        return GoalResponse.ACCEPT

    def _navigate_to_pose_cancel_callback(self, goal_handle):
        """Accept or reject navigation goal cancellation"""
        self.get_logger().info(f'Received navigation goal cancellation request')
        return CancelResponse.ACCEPT

    async def _navigate_to_pose_execute(self, goal_handle):
        """Execute navigation goal"""
        self.get_logger().info('Executing navigation goal')

        # Update state
        original_state = self.current_state
        self.current_state = RobotState.NAVIGATING

        # Simulate navigation execution
        feedback_msg = Fibonacci.Feedback()
        feedback_msg.sequence = [0, 1]

        result = Fibonacci.Result()
        result.sequence = []

        # Simulate navigation steps
        for i in range(1, goal_handle.request.order):
            if goal_handle.is_cancel_requested:
                goal_handle.canceled()
                self.get_logger().info('Navigation goal canceled')

                # Restore original state
                self.current_state = original_state
                return result

            # Add next Fibonacci number (simulating navigation progress)
            next_num = feedback_msg.sequence[-1] + feedback_msg.sequence[-2]
            feedback_msg.sequence.append(next_num)

            # Publish feedback
            goal_handle.publish_feedback(feedback_msg)

            # Sleep to simulate processing (would be actual navigation in real system)
            time.sleep(0.1)

        # Complete successfully
        goal_handle.succeed()
        result.sequence = feedback_msg.sequence
        self.get_logger().info(f'Navigation completed: {result.sequence}')

        # Restore original state
        self.current_state = original_state
        return result

    def _control_loop(self):
        """Main control loop"""
        if self.current_state == RobotState.EMERGENCY_STOP:
            # Emergency stop - publish zero velocity
            cmd = Twist()
            self.cmd_vel_pub.publish(cmd)
            return

        # Example control logic
        cmd = Twist()

        # Simple obstacle avoidance based on scan data
        if self.scan_data and self._is_obstacle_ahead():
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

        # Update diagnostic counter
        self.diag_counter += 1

    def _is_obstacle_ahead(self):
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

    def _diagnostics_loop(self):
        """Publish diagnostic information"""
        current_time = self.get_clock().now()
        elapsed = (current_time - self.last_diag_time).nanoseconds / 1e9

        diag_msg = String()
        diag_msg.data = (
            f'Diag: {self.diag_counter}, Elapsed: {elapsed:.2f}s, '
            f'State: {self.current_state.name}, '
            f'Freq: {self.diag_counter/elapsed:.2f}Hz'
        )

        self.diag_pub.publish(diag_msg)
        self.last_diag_time = current_time

    def _broadcast_transforms(self):
        """Broadcast coordinate transforms"""
        # Example: broadcast robot base link transform
        t = TransformStamped()

        t.header.stamp = self.get_clock().now().to_msg()
        t.header.frame_id = 'odom'
        t.child_frame_id = 'base_link'

        # Simulate robot movement for transform
        t.transform.translation.x = 1.0  # Would come from odometry in real system
        t.transform.translation.y = 0.0
        t.transform.translation.z = 0.0

        # Identity rotation (facing forward)
        t.transform.rotation.x = 0.0
        t.transform.rotation.y = 0.0
        t.transform.rotation.z = 0.0
        t.transform.rotation.w = 1.0

        self.tf_broadcaster.sendTransform(t)

    def destroy_node(self):
        """Clean up resources when node is destroyed"""
        self.get_logger().info('Cleaning up node resources...')

        # Destroy action server
        self.nav_action_server.destroy()

        super().destroy_node()


def main(args=None):
    """Main function to run the complete ROS 2 node"""
    rclpy.init(args=args)

    node = CompleteROS2Node()

    # Use multi-threaded executor to handle all callback groups
    executor = MultiThreadedExecutor(num_threads=4)
    executor.add_node(node)

    try:
        node.get_logger().info('Starting complete ROS 2 node...')
        executor.spin()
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