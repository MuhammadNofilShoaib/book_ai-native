# Common Failure Modes & Debugging Tips

## Failure Modes in ROS 2 Architecture

### 1. Communication Failures

#### Problem: Node Discovery Failures
- **Symptoms**: Nodes unable to communicate, topics/services not found
- **Causes**:
  - Network configuration issues (multicast, firewalls)
  - Different RMW implementations between nodes
  - Network interface selection problems
  - Hostname/IP address mismatches
- **Solutions**:
  - Verify network connectivity with `ping`
  - Check DDS/RMW configuration consistency
  - Use `ros2 node list` to verify node discovery
  - Set `ROS_DOMAIN_ID` consistently across nodes
- **Debugging**:
  - Use `ros2 topic list` to check topic discovery
  - Use `ros2 service list` to check service discovery
  - Check network configuration with `ifconfig` or `ip addr`

```bash
# Example debugging commands:
export ROS_DOMAIN_ID=0
ros2 node list
ros2 topic list
ros2 daemon status
```

#### Problem: Message Serialization Failures
- **Symptoms**: Nodes crash when publishing/subscribing, data corruption
- **Causes**:
  - Message type mismatches between publisher and subscriber
  - Custom message definitions not properly built
  - ABI incompatibilities between different ROS 2 versions
- **Solutions**:
  - Ensure all nodes use compatible message definitions
  - Rebuild workspace after message changes: `colcon build --packages-select my_msgs`
  - Use `ros2 interface show` to verify message structure
- **Debugging**:
  - Use `ros2 topic echo` to inspect message structure
  - Check build logs for message generation errors

### 2. Quality of Service (QoS) Issues

#### Problem: QoS Profile Mismatches
- **Symptoms**: No communication between nodes despite topic discovery
- **Causes**: Incompatible QoS policies (reliability, durability, history)
- **Solutions**:
  - Ensure compatible QoS profiles between publishers and subscribers
  - Use `rmw_qos_profile_default` when unsure
  - Match QoS settings across distributed systems
- **Debugging**:
  - Use `ros2 topic info -v` to see detailed QoS settings
  - Check ROS 2 documentation for QoS compatibility rules

#### Problem: Resource Exhaustion with QoS
- **Symptoms**: Memory leaks, performance degradation
- **Causes**:
  - Large history depths causing memory accumulation
  - Transient local durability storing excessive historical data
- **Solutions**:
  - Use appropriate history depth for application needs
  - Monitor memory usage during operation
  - Consider using volatile durability for high-frequency data
- **Debugging**:
  - Monitor system resources with `htop` or `top`
  - Use `ros2 doctor` to diagnose system issues

### 3. Real-time and Timing Issues

#### Problem: Timing Violations
- **Symptoms**: Missed deadlines, inconsistent control loops
- **Causes**:
  - Insufficient CPU priority for real-time threads
  - Memory allocation causing garbage collection pauses
  - Blocking I/O operations in control loops
- **Solutions**:
  - Use real-time scheduling policies (SCHED_FIFO)
  - Lock memory with `mlockall()` to prevent page faults
  - Minimize dynamic memory allocation in critical paths
- **Debugging**:
  - Monitor timing with ROS 2 diagnostics
  - Use `ros2 run tracetools trace` for performance analysis

#### Problem: Control Loop Frequency Issues
- **Symptoms**: Unstable control, jerky motion, poor performance
- **Causes**:
  - Control loops running too slowly or too fast
  - Inconsistent timing causing integration errors
- **Solutions**:
  - Use appropriate timer frequencies for control tasks
  - Implement proper integration for state estimation
  - Monitor actual vs. desired loop frequencies
- **Debugging**:
  - Log actual execution times
  - Use oscilloscopes or timing tools to measure performance

### 4. Parameter System Failures

#### Problem: Parameter Validation Failures
- **Symptoms**: Nodes failing to start due to invalid parameters
- **Causes**:
  - Invalid parameter types or values
  - Missing required parameters
  - Parameter callback failures
- **Solutions**:
  - Implement proper parameter validation callbacks
  - Provide sensible default values
  - Use parameter descriptors for validation
- **Debugging**:
  - Use `ros2 param list` to see available parameters
  - Use `ros2 param get <node> <param>` to check values

#### Problem: Parameter Synchronization Issues
- **Symptoms**: Inconsistent parameter values across nodes
- **Causes**:
  - Parameters changing during operation without notification
  - Race conditions in parameter updates
- **Solutions**:
  - Use parameter callbacks to handle changes
  - Implement proper synchronization for shared parameters
  - Validate parameters before applying changes
- **Debugging**:
  - Monitor parameter changes with logging
  - Use `ros2 param dump` to save parameter configurations

### 5. Lifecycle Management Issues

#### Problem: Node Lifecycle State Conflicts
- **Symptoms**: Nodes stuck in incorrect states, unable to activate/deactivate
- **Causes**:
  - Improper lifecycle implementation
  - State transition failures
  - Missing lifecycle callbacks
- **Solutions**:
  - Follow proper lifecycle design patterns
  - Implement error handling for state transitions
  - Use managed nodes for complex lifecycle management
- **Debugging**:
  - Use `ros2 lifecycle list` to check node states
  - Monitor lifecycle transitions with logging

### 6. Memory Management Issues

#### Problem: Memory Leaks in Publishers/Subscribers
- **Symptoms**: Gradually increasing memory usage over time
- **Causes**:
  - Unreleased message objects
  - Queued messages not being processed
  - Circular references preventing garbage collection
- **Solutions**:
  - Properly destroy publishers/subscribers in node cleanup
  - Use appropriate QoS history settings
  - Monitor memory usage patterns
- **Debugging**:
  - Use memory profiling tools (Valgrind for C++, memory_profiler for Python)
  - Monitor memory usage with `top` or `htop`

#### Problem: Memory Allocation in Real-time Loops
- **Symptoms**: Control loop timing violations, unpredictable behavior
- **Causes**:
  - Dynamic memory allocation in control loops
  - Garbage collection pauses in Python
- **Solutions**:
  - Pre-allocate memory pools
  - Use lock-free data structures
  - Implement object recycling
- **Debugging**:
  - Profile memory allocation patterns
  - Monitor garbage collection if using Python

### 7. Security-Related Failures

#### Problem: Authentication Failures
- **Symptoms**: Nodes unable to communicate due to security configuration
- **Causes**:
  - Incorrect certificate configuration
  - Mismatched security policies
  - Certificate expiration
- **Solutions**:
  - Verify certificate paths and permissions
  - Check security policy files
  - Use `ros2 security generate` for certificate generation
- **Debugging**:
  - Check security configuration with `ros2 security verify`
  - Monitor security logs

### 8. Distributed System Issues

#### Problem: Network Partitioning
- **Symptoms**: Partial system communication, inconsistent state
- **Causes**:
  - Network segmentation or partitioning
  - Firewall blocking DDS multicast traffic
  - Network congestion
- **Solutions**:
  - Configure firewalls to allow DDS traffic
  - Use unicast discovery if multicast is problematic
  - Implement network resilience strategies
- **Debugging**:
  - Use network monitoring tools (wireshark, tcpdump)
  - Check multicast functionality with network tools

#### Problem: Clock Synchronization Issues
- **Symptoms**: Timestamp inconsistencies, timing errors
- **Causes**:
  - Different clock sources across nodes
  - Clock drift in distributed systems
  - Mixed use of system and simulation time
- **Solutions**:
  - Use consistent time sources (NTP, PTP)
  - Implement proper simulation time handling
  - Use synchronized timestamps where needed
- **Debugging**:
  - Monitor clock differences with logging
  - Use `ros2 topic hz` to check message rates

### Debugging Tools and Techniques

#### ROS 2 Diagnostic Tools
```python
# Example: Comprehensive node health monitoring
import rclpy
from rclpy.node import Node
from diagnostic_msgs.msg import DiagnosticArray, DiagnosticStatus
from std_msgs.msg import Header
import psutil
import time

class HealthMonitorNode(Node):
    def __init__(self):
        super().__init__('health_monitor')

        # Publisher for diagnostic information
        self.diag_pub = self.create_publisher(DiagnosticArray, '/diagnostics', 10)

        # Timer for health checks
        self.health_timer = self.create_timer(1.0, self.health_check)

        self.get_logger().info('Health Monitor Node Started')

    def health_check(self):
        """Perform system health checks"""
        diag_array = DiagnosticArray()
        diag_array.header.stamp = self.get_clock().now().to_msg()

        # Check CPU usage
        cpu_percent = psutil.cpu_percent(interval=None)
        cpu_status = DiagnosticStatus()
        cpu_status.name = 'CPU Usage'
        cpu_status.level = DiagnosticStatus.WARN if cpu_percent > 80 else DiagnosticStatus.OK
        cpu_status.message = f'CPU usage: {cpu_percent}%'
        cpu_status.hardware_id = 'cpu'
        cpu_status.values = [
            {'key': 'CPU Percent', 'value': str(cpu_percent)},
            {'key': 'Status', 'value': 'OK' if cpu_percent <= 80 else 'HIGH'}
        ]

        # Check memory usage
        memory = psutil.virtual_memory()
        mem_status = DiagnosticStatus()
        mem_status.name = 'Memory Usage'
        mem_status.level = DiagnosticStatus.WARN if memory.percent > 85 else DiagnosticStatus.OK
        mem_status.message = f'Memory usage: {memory.percent}%'
        mem_status.hardware_id = 'memory'
        mem_status.values = [
            {'key': 'Memory Percent', 'value': str(memory.percent)},
            {'key': 'Available MB', 'value': str(int(memory.available / 1024 / 1024))}
        ]

        # Check disk usage
        disk = psutil.disk_usage('/')
        disk_percent = (disk.used / disk.total) * 100
        disk_status = DiagnosticStatus()
        disk_status.name = 'Disk Usage'
        disk_status.level = DiagnosticStatus.WARN if disk_percent > 90 else DiagnosticStatus.OK
        disk_status.message = f'Disk usage: {disk_percent:.1f}%'
        disk_status.hardware_id = 'disk'
        disk_status.values = [
            {'key': 'Disk Percent', 'value': f'{disk_percent:.1f}'},
            {'key': 'Free GB', 'value': f'{disk.free / 1024**3:.1f}'}
        ]

        diag_array.status = [cpu_status, mem_status, disk_status]
        self.diag_pub.publish(diag_array)

def main(args=None):
    rclpy.init(args=args)
    node = HealthMonitorNode()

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

#### Logging and Monitoring
```python
# Example: Enhanced logging for debugging
import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile
from std_msgs.msg import String
import traceback
import sys

class DebuggingNode(Node):
    def __init__(self):
        super().__init__('debugging_node')

        # Create publisher with debug QoS
        qos = QoSProfile(depth=10)
        self.pub = self.create_publisher(String, 'debug_output', qos)

        # Timer for debug operations
        self.debug_timer = self.create_timer(0.1, self.debug_operation)

        self.iteration_count = 0

    def debug_operation(self):
        """Perform operation with comprehensive debugging"""
        try:
            self.iteration_count += 1

            # Log entry
            self.get_logger().debug(f'Iteration {self.iteration_count} started')

            # Simulate some operation that might fail
            if self.iteration_count % 100 == 0:
                # Simulate occasional error
                raise ValueError(f'Simulated error at iteration {self.iteration_count}')

            # Normal operation
            msg = String()
            msg.data = f'Debug message {self.iteration_count}'
            self.pub.publish(msg)

            # Log success
            self.get_logger().info(f'Published message {self.iteration_count}')

        except Exception as e:
            # Comprehensive error logging
            self.get_logger().error(f'Error in iteration {self.iteration_count}: {str(e)}')
            self.get_logger().error(f'Traceback: {traceback.format_exc()}')

            # Attempt recovery or graceful degradation
            self.handle_error(e)

    def handle_error(self, error):
        """Handle errors gracefully"""
        # Log error details
        error_msg = String()
        error_msg.data = f'ERROR: {type(error).__name__}: {str(error)}'
        self.pub.publish(error_msg)

def main(args=None):
    rclpy.init(args=args)
    node = DebuggingNode()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        node.get_logger().info('Shutting down with keyboard interrupt')
    except Exception as e:
        node.get_logger().error(f'Unexpected error: {str(e)}')
        node.get_logger().error(traceback.format_exc())
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
```

### Debugging Workflow

#### 1. Initial Diagnosis
1. **Check Node Status**: `ros2 node list` and `ros2 node info <node>`
2. **Verify Topic Communication**: `ros2 topic list` and `ros2 topic echo`
3. **Check Parameter Values**: `ros2 param list` and `ros2 param get`
4. **Monitor System Resources**: `htop`, `iotop`, network tools

#### 2. Detailed Analysis
1. **Enable Verbose Logging**: Set appropriate log levels
2. **Use Diagnostic Tools**: `ros2 doctor`, `ros2 bag` for data analysis
3. **Trace Performance**: `tracetools` for detailed performance analysis
4. **Network Analysis**: Wireshark, netstat for network issues

#### 3. Resolution Strategy
1. **Isolate the Problem**: Test components individually
2. **Reproduce the Issue**: Create minimal reproduction case
3. **Verify Fixes**: Test fix in controlled environment
4. **Document Solution**: Record solution for future reference

### Common Debugging Commands

```bash
# System-wide debugging
ros2 doctor                    # Comprehensive system diagnosis
ros2 daemon status            # Check ROS 2 daemon status
ros2 run demo_nodes_cpp talker   # Test basic functionality
ros2 run demo_nodes_py listener  # Test basic functionality

# Node-specific debugging
ros2 node list                # List all active nodes
ros2 node info <node_name>    # Detailed node information
ros2 run <pkg> <exec> --ros-args -p param_name:=value  # Override parameters

# Topic debugging
ros2 topic list               # List all topics
ros2 topic info <topic>       # Detailed topic information
ros2 topic echo <topic>       # Monitor topic data
ros2 topic hz <topic>         # Check message frequency
ros2 topic bw <topic>         # Check bandwidth usage

# Service debugging
ros2 service list             # List all services
ros2 service info <service>   # Detailed service information
ros2 service call <service> <type> <request>  # Test service call

# Parameter debugging
ros2 param list <node>        # List node parameters
ros2 param get <node> <param> # Get parameter value
ros2 param set <node> <param> <value>  # Set parameter value
ros2 param dump <node>        # Save all parameters to file

# Lifecycle debugging
ros2 lifecycle list <node>    # Check lifecycle state
ros2 lifecycle get <node>     # Get current state
ros2 lifecycle set <node> <transition>  # Trigger state transition
```

Understanding these failure modes and having appropriate debugging techniques is essential for developing robust ROS 2 systems that can operate reliably in real-world applications.