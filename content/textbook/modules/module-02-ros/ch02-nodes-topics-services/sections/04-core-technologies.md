# Core Technologies

## Technologies in ROS 2 Communication Systems

### ROS 2 Client Libraries

#### rclpy (Python Client Library)
- **Purpose**: Python interface to ROS 2
- **Features**:
  - Node creation and management
  - Publisher/subscriber implementation
  - Service/client implementation
  - Action client/server implementation
  - Parameter management
  - Timer and callback handling
- **Dependencies**: Python 3.5+, rcl, rmw, rosidl
- **Use Case**: Prototyping, scripting, rapid development

**Example Implementation**:
```python
#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from std_msgs.msg import String
from std_srvs.srv import SetBool
from example_interfaces.action import Fibonacci
from rclpy.action import ActionServer
from rclpy.qos import QoSProfile, ReliabilityPolicy, DurabilityPolicy

class CoreTechNode(Node):
    def __init__(self):
        super().__init__('core_tech_node')

        # QoS Profile
        qos_profile = QoSProfile(
            depth=10,
            reliability=ReliabilityPolicy.RELIABLE,
            durability=DurabilityPolicy.VOLATILE
        )

        # Publisher
        self.publisher = self.create_publisher(String, 'core_tech_topic', qos_profile)

        # Subscriber
        self.subscription = self.create_subscription(
            String,
            'input_topic',
            self.subscription_callback,
            qos_profile
        )

        # Service
        self.service = self.create_service(SetBool, 'core_tech_service', self.service_callback)

        # Action Server
        self.action_server = ActionServer(
            self,
            Fibonacci,
            'core_tech_action',
            self.execute_callback
        )

        # Timer
        self.timer = self.create_timer(0.5, self.timer_callback)

        self.counter = 0
        self.get_logger().info('Core Tech Node initialized')

    def subscription_callback(self, msg):
        self.get_logger().info(f'Received: {msg.data}')
        response_msg = String()
        response_msg.data = f'Echo: {msg.data}'
        self.publisher.publish(response_msg)

    def service_callback(self, request, response):
        self.get_logger().info(f'Service called with: {request.data}')
        response.success = True
        response.message = f'Processed request: {request.data}'
        return response

    def execute_callback(self, goal_handle):
        self.get_logger().info('Executing action...')

        feedback_msg = Fibonacci.Feedback()
        feedback_msg.sequence = [0, 1]

        for i in range(1, goal_handle.request.order):
            if goal_handle.is_cancel_requested:
                goal_handle.canceled()
                result = Fibonacci.Result()
                result.sequence = feedback_msg.sequence
                return result

            feedback_msg.sequence.append(
                feedback_msg.sequence[-1] + feedback_msg.sequence[-2]
            )

            goal_handle.publish_feedback(feedback_msg)

        goal_handle.succeed()
        result = Fibonacci.Result()
        result.sequence = feedback_msg.sequence
        return result

    def timer_callback(self):
        msg = String()
        msg.data = f'Core tech message {self.counter}'
        self.publisher.publish(msg)
        self.counter += 1

def main(args=None):
    rclpy.init(args=args)
    node = CoreTechNode()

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

#### rclcpp (C++ Client Library)
- **Purpose**: C++ interface to ROS 2
- **Features**:
  - High-performance node implementation
  - Template-based message handling
  - Advanced memory management
  - Real-time optimization capabilities
  - Direct access to low-level features
- **Dependencies**: C++17, rcl, rmw, rosidl
- **Use Case**: Production systems, performance-critical applications

**Example Implementation**:
```cpp
#include <memory>
#include <string>
#include <vector>

#include "rclcpp/rclcpp.hpp"
#include "std_msgs/msg/string.hpp"
#include "std_srvs/srv/set_bool.hpp"
#include "example_interfaces/action/fibonacci.hpp"

using namespace std::chrono_literals;

class CoreTechCppNode : public rclcpp::Node
{
public:
    CoreTechCppNode() : Node("core_tech_cpp_node"), counter_(0)
    {
        // Publisher
        publisher_ = this->create_publisher<std_msgs::msg::String>(
            "core_tech_topic", 10);

        // Subscriber
        subscription_ = this->create_subscription<std_msgs::msg::String>(
            "input_topic",
            10,
            [this](const std_msgs::msg::String::SharedPtr msg) {
                RCLCPP_INFO(this->get_logger(), "Received: %s", msg->data.c_str());
                auto response_msg = std_msgs::msg::String();
                response_msg.data = "Echo: " + msg->data;
                publisher_->publish(response_msg);
            });

        // Service
        service_ = this->create_service<std_srvs::srv::SetBool>(
            "core_tech_service",
            [this](const std::shared_ptr<std_srvs::srv::SetBool::Request> request,
                   std::shared_ptr<std_srvs::srv::SetBool::Response> response) {
                RCLCPP_INFO(this->get_logger(), "Service called with: %s",
                           request->data ? "true" : "false");
                response->success = true;
                response->message = "Processed request";
            });

        // Action Server
        using namespace std::placeholders;
        action_server_ = rclcpp_action::create_server<example_interfaces::action::Fibonacci>(
            this->get_node_base_interface(),
            this->get_node_clock_interface(),
            this->get_node_logging_interface(),
            this->get_node_waitables_interface(),
            "core_tech_action",
            std::bind(&CoreTechCppNode::handle_goal, this, _1, _2),
            std::bind(&CoreTechCppNode::handle_cancel, this, _1),
            std::bind(&CoreTechCppNode::handle_accepted, this, _1));

        // Timer
        timer_ = this->create_wall_timer(
            500ms, [this]() { this->timer_callback(); });

        RCLCPP_INFO(this->get_logger(), "Core Tech C++ Node initialized");
    }

private:
    void timer_callback()
    {
        auto message = std_msgs::msg::String();
        message.data = "Core tech C++ message " + std::to_string(counter_++);
        RCLCPP_INFO(this->get_logger(), "Publishing: '%s'", message.data.c_str());
        publisher_->publish(message);
    }

    rclcpp_action::GoalResponse handle_goal(
        const rclcpp_action::GoalUUID & uuid,
        std::shared_ptr<const example_interfaces::action::Fibonacci::Goal> goal)
    {
        RCLCPP_INFO(this->get_logger(), "Received goal request");
        return rclcpp_action::GoalResponse::ACCEPT_AND_EXECUTE;
    }

    rclcpp_action::CancelResponse handle_cancel(
        const std::shared_ptr<rclcpp_action::ServerGoalHandle<example_interfaces::action::Fibonacci>> goal_handle)
    {
        RCLCPP_INFO(this->get_logger(), "Received request to cancel goal");
        return rclcpp_action::CancelResponse::ACCEPT;
    }

    void handle_accepted(const std::shared_ptr<rclcpp_action::ServerGoalHandle<example_interfaces::action::Fibonacci>> goal_handle)
    {
        using namespace std::placeholders;
        std::thread{std::bind(&CoreTechCppNode::execute, this, _1), goal_handle}.detach();
    }

    void execute(const std::shared_ptr<rclcpp_action::ServerGoalHandle<example_interfaces::action::Fibonacci>> goal_handle)
    {
        RCLCPP_INFO(this->get_logger(), "Executing goal...");

        auto feedback = std::make_shared<example_interfaces::action::Fibonacci::Feedback>();
        auto result = std::make_shared<example_interfaces::action::Fibonacci::Result>();

        feedback->sequence = {0, 1};

        for (int i = 1; i < goal_handle->get_goal()->order; ++i) {
            if (goal_handle->is_canceling()) {
                result->sequence = feedback->sequence;
                goal_handle->canceled(result);
                RCLCPP_INFO(this->get_logger(), "Goal canceled");
                return;
            }

            feedback->sequence.push_back(
                feedback->sequence[feedback->sequence.size() - 1] +
                feedback->sequence[feedback->sequence.size() - 2]);

            goal_handle->publish_feedback(feedback);
        }

        result->sequence = feedback->sequence;
        goal_handle->succeed(result);
        RCLCPP_INFO(this->get_logger(), "Goal succeeded");
    }

    rclcpp::Publisher<std_msgs::msg::String>::SharedPtr publisher_;
    rclcpp::Subscription<std_msgs::msg::String>::SharedPtr subscription_;
    rclcpp::Service<std_srvs::srv::SetBool>::SharedPtr service_;
    rclcpp_action::Server<example_interfaces::action::Fibonacci>::SharedPtr action_server_;
    rclcpp::TimerBase::SharedPtr timer_;
    size_t counter_;
};

int main(int argc, char * argv[])
{
    rclcpp::init(argc, argv);
    rclcpp::spin(std::make_shared<CoreTechCppNode>());
    rclcpp::shutdown();
    return 0;
}
```

### DDS (Data Distribution Service) Implementations

#### Fast DDS (eProsima)
- **Features**:
  - High-performance implementation
  - Real-time capabilities
  - Security support
  - Micro-ROS compatibility
- **Use Case**: Performance-critical applications
- **Configuration Example**:
```xml
<?xml version="1.0" encoding="UTF-8" ?>
<dds>
    <profiles xmlns="http://www.eprosima.com/XMLSchemas/fastRTPS_Profiles">
        <transport_descriptors>
            <transport_descriptor>
                <transport_id>CustomUdpTransport</transport_id>
                <type>UDPv4</type>
            </transport_descriptor>
        </transport_descriptors>

        <participant profile_name="participant_profile" is_default_profile="true">
            <rtps>
                <userTransports>
                    <transport_id>CustomUdpTransport</transport_id>
                </userTransports>
                <useBuiltinTransports>false</useBuiltinTransports>
                <builtin>
                    <discovery_config>
                        <leaseDuration>10</leaseDuration>
                    </discovery_config>
                </builtin>
            </rtps>
        </participant>
    </profiles>
</dds>
```

#### Cyclone DDS (Eclipse)
- **Features**:
  - Open-source implementation
  - Lightweight footprint
  - Good interoperability
  - Active development
- **Use Case**: General-purpose applications
- **Configuration Example**:
```xml
<CycloneDDS>
    <Domain Id="any">
        <General>
            <NetworkInterfaceAddress>auto</NetworkInterfaceAddress>
        </General>
        <Internal>
            <Watermarks>
                <WhcHigh>500kB</WhcHigh>
                <WhcLow>100kB</WhcLow>
            </Watermarks>
        </Internal>
    </Domain>
</CycloneDDS>
```

#### RTI Connext DDS
- **Features**:
  - Commercial-grade reliability
  - Advanced security features
  - Professional support
  - Industry certifications
- **Use Case**: Safety-critical and commercial applications

### Quality of Service (QoS) Technologies

#### QoS Policy Implementation
```python
from rclpy.qos import (
    QoSProfile,
    ReliabilityPolicy,
    DurabilityPolicy,
    HistoryPolicy,
    LivelinessPolicy
)

# Different QoS profiles for different use cases
reliable_qos = QoSProfile(
    reliability=ReliabilityPolicy.RELIABLE,
    durability=DurabilityPolicy.TRANSIENT_LOCAL,
    history=HistoryPolicy.KEEP_ALL,
    depth=1
)

best_effort_qos = QoSProfile(
    reliability=ReliabilityPolicy.BEST_EFFORT,
    durability=DurabilityPolicy.VOLATILE,
    history=HistoryPolicy.KEEP_LAST,
    depth=1
)

sensor_qos = QoSProfile(
    reliability=ReliabilityPolicy.BEST_EFFORT,
    durability=DurabilityPolicy.VOLATILE,
    history=HistoryPolicy.KEEP_LAST,
    depth=10
)

# Advanced QoS with additional policies
advanced_qos = QoSProfile(
    reliability=ReliabilityPolicy.RELIABLE,
    durability=DurabilityPolicy.VOLATILE,
    history=HistoryPolicy.KEEP_LAST,
    depth=5,
    deadline=(0, 100000000),  # 100ms deadline
    lifespan=(1, 0),         # 1 second lifespan
    liveliness=LivelinessPolicy.AUTOMATIC,
    liveliness_lease_duration=(0, 500000000)  # 500ms lease
)
```

### Message Generation Technologies

#### rosidl (ROS Interface Definition Language)
- **Purpose**: Interface definition and code generation
- **Features**:
  - Message definition (.msg files)
  - Service definition (.srv files)
  - Action definition (.action files)
  - Multi-language support
  - Type support generation

**Example Message Definition (.msg)**:
```
# SensorData.msg
Header header
float32 temperature
float32 humidity
uint8[] raw_data
bool valid
`

**Example Service Definition (.srv)**:
```
# ComputePath.srv
geometry_msgs/PoseStamped start
geometry_msgs/PoseStamped goal
---
nav_msgs/Path path
bool success
string message
`

**Example Action Definition (.action)**:
```
# MoveToPose.action
geometry_msgs/PoseStamped target_pose
---
nav_msgs/Path resulting_path
---
float32 distance_remaining
`

### Parameter System Technologies

#### Parameter Management
```python
from rcl_interfaces.msg import ParameterDescriptor, FloatingPointRange, IntegerRange

class ParameterTechNode(Node):
    def __init__(self):
        super().__init__('parameter_tech_node')

        # Declare parameters with descriptors
        velocity_descriptor = ParameterDescriptor(
            description='Maximum linear velocity of the robot',
            floating_point_range=[FloatingPointRange(from_value=0.0, to_value=5.0, step=0.1)]
        )
        self.declare_parameter('max_linear_velocity', 1.0, velocity_descriptor)

        safety_descriptor = ParameterDescriptor(
            description='Safety distance threshold',
            floating_point_range=[FloatingPointRange(from_value=0.1, to_value=2.0, step=0.01)]
        )
        self.declare_parameter('safety_distance', 0.5, safety_descriptor)

        # Add parameter callback
        self.add_on_set_parameters_callback(self.parameter_callback)

    def parameter_callback(self, params):
        """Validate and accept/reject parameter changes"""
        from rcl_interfaces.msg import SetParametersResult

        for param in params:
            if param.name == 'max_linear_velocity':
                if param.value < 0.0 or param.value > 5.0:
                    return SetParametersResult(successful=False,
                                            reason='Velocity out of range (0-5 m/s)')
            elif param.name == 'safety_distance':
                if param.value < 0.1 or param.value > 2.0:
                    return SetParametersResult(successful=False,
                                            reason='Safety distance out of range (0.1-2.0 m)')

        return SetParametersResult(successful=True)
```

### Service and Action Technologies

#### Service Implementation Patterns
```python
from std_srvs.srv import Trigger, SetBool
import threading
import time

class ServiceTechNode(Node):
    def __init__(self):
        super().__init__('service_tech_node')

        # Synchronous service
        self.sync_service = self.create_service(
            Trigger, 'sync_service', self.sync_service_callback)

        # Asynchronous service
        self.async_service = self.create_service(
            SetBool, 'async_service', self.async_service_callback)

        # Service with custom interface
        self.custom_service = self.create_service(
            SetBool, 'custom_service', self.custom_service_callback)

    def sync_service_callback(self, request, response):
        """Synchronous service callback - blocks until complete"""
        self.get_logger().info('Processing synchronous request')

        # Simulate some processing time
        time.sleep(0.1)

        response.success = True
        response.message = 'Synchronous request processed'
        return response

    def async_service_callback(self, request, response):
        """Asynchronous service callback with threading"""
        def long_running_task():
            self.get_logger().info('Starting long-running task')
            time.sleep(2.0)  # Simulate long task
            self.get_logger().info('Long-running task completed')

        # Start task in separate thread
        thread = threading.Thread(target=long_running_task)
        thread.start()

        response.success = True
        response.message = 'Long-running task started'
        return response

    def custom_service_callback(self, request, response):
        """Custom service with validation"""
        if request.data:
            self.get_logger().info('Service enabled')
            response.success = True
            response.message = 'Service enabled successfully'
        else:
            self.get_logger().info('Service disabled')
            response.success = True
            response.message = 'Service disabled successfully'
        return response
```

#### Action Implementation Patterns
```python
from rclpy.action import ActionServer, GoalResponse, CancelResponse
from example_interfaces.action import Fibonacci
import threading
import time

class ActionTechNode(Node):
    def __init__(self):
        super().__init__('action_tech_node')

        # Action server with goal callback
        self.action_server = ActionServer(
            self,
            Fibonacci,
            'fibonacci_action',
            self.execute_callback,
            goal_callback=self.goal_callback,
            cancel_callback=self.cancel_callback
        )

    def goal_callback(self, goal_request):
        """Called when a goal is received"""
        self.get_logger().info(f'Received goal request with order: {goal_request.order}')

        # Accept all goals for this example
        # In real system, you might reject based on current state
        return GoalResponse.ACCEPT

    def cancel_callback(self, goal_handle):
        """Called when a goal cancellation is requested"""
        self.get_logger().info('Received cancel request')
        return CancelResponse.ACCEPT

    def execute_callback(self, goal_handle):
        """Execute the goal with feedback and cancellation handling"""
        self.get_logger().info('Executing goal...')

        # Initialize feedback
        feedback_msg = Fibonacci.Feedback()
        feedback_msg.sequence = [0, 1]

        # Execute the goal with cancellation checking
        for i in range(1, goal_handle.request.order):
            # Check if the goal was cancelled
            if goal_handle.is_cancel_requested:
                goal_handle.canceled()
                result = Fibonacci.Result()
                result.sequence = feedback_msg.sequence
                self.get_logger().info('Goal canceled')
                return result

            # Calculate next Fibonacci number
            next_num = feedback_msg.sequence[-1] + feedback_msg.sequence[-2]
            feedback_msg.sequence.append(next_num)

            # Publish feedback
            goal_handle.publish_feedback(feedback_msg)
            self.get_logger().info(f'Published feedback: {feedback_msg.sequence}')

            # Simulate processing time
            time.sleep(0.1)

        # Goal completed successfully
        goal_handle.succeed()
        result = Fibonacci.Result()
        result.sequence = feedback_msg.sequence
        self.get_logger().info(f'Goal succeeded with result: {result.sequence}')
        return result
```

### Communication Pattern Technologies

#### Publisher-Subscriber Patterns
```python
from sensor_msgs.msg import LaserScan, Image
from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry
import numpy as np

class CommunicationPatternsNode(Node):
    def __init__(self):
        super().__init__('communication_patterns_node')

        # Different publishers for different data types
        self.laser_pub = self.create_publisher(LaserScan, 'scan', 10)
        self.image_pub = self.create_publisher(Image, 'camera/image_raw', 10)
        self.cmd_vel_pub = self.create_publisher(Twist, 'cmd_vel', 10)
        self.odom_pub = self.create_publisher(Odometry, 'odom', 10)

        # Subscribers with different QoS profiles
        self.laser_sub = self.create_subscription(
            LaserScan, 'scan', self.laser_callback, 10)
        self.odom_sub = self.create_subscription(
            Odometry, 'odom', self.odom_callback, 10)

    def laser_callback(self, msg):
        """Process laser scan data"""
        # Example: Find closest obstacle
        if len(msg.ranges) > 0:
            valid_ranges = [r for r in msg.ranges if not np.isnan(r) and not np.isinf(r)]
            if valid_ranges:
                min_distance = min(valid_ranges)
                self.get_logger().info(f'Closest obstacle: {min_distance:.2f}m')

    def odom_callback(self, msg):
        """Process odometry data"""
        x = msg.pose.pose.position.x
        y = msg.pose.pose.position.y
        self.get_logger().info(f'Position: ({x:.2f}, {y:.2f})')
```

### Middleware Interface Technologies

#### RMW (ROS Middleware Interface)
The ROS Middleware Interface abstracts different DDS implementations:

- **rmw_fastrtps**: For Fast DDS
- **rmw_cyclonedds**: For Cyclone DDS
- **rmw_connextdds**: For RTI Connext DDS
- **rmw_zenohdds**: For Eclipse Zenoh

Each RMW implementation provides the same API regardless of the underlying DDS vendor, allowing ROS 2 to work with different DDS implementations transparently.

### Build System Technologies

#### Colcon Build System
```python
# setup.py for Python packages
from setuptools import setup

package_name = 'core_tech_examples'

setup(
    name=package_name,
    version='0.0.0',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Your Name',
    maintainer_email='your.email@example.com',
    description='Examples of core ROS 2 technologies',
    license='Apache License 2.0',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'core_tech_node = core_tech_examples.core_tech_node:main',
            'service_tech_node = core_tech_examples.service_tech_node:main',
        ],
    },
)
```

### Comparison of Key Technologies

| Technology | Performance | Real-time | Security | Ease of Use | Use Case |
|------------|-------------|-----------|----------|-------------|----------|
| Fast DDS | High | Excellent | Good | Moderate | Performance-critical |
| Cyclone DDS | Good | Good | Good | Easy | General purpose |
| RTI Connext DDS | High | Excellent | Excellent | Complex | Commercial/Safety-critical |
| rclpy | Moderate | Limited | Good | Easy | Prototyping, scripting |
| rclcpp | High | Excellent | Good | Complex | Production systems |

These core technologies form the foundation of ROS 2's communication system, providing the necessary infrastructure for developing distributed robotic applications with appropriate levels of reliability, performance, and safety.