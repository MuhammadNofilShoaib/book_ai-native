# Common Failure Modes & Debugging Tips

## Failure Modes in ROS 2 Communication Systems

### 1. Topic Communication Failures

#### Problem: Topic Connection Failures
- **Symptoms**: Nodes cannot communicate, messages not received, empty topic lists
- **Root Causes**:
  - Network configuration issues (multicast, firewalls)
  - Different ROS_DOMAIN_ID values
  - Different RMW implementations between nodes
  - Incorrect topic names or typos
  - Network interface binding issues
- **Solutions**:
  - Verify ROS_DOMAIN_ID consistency across nodes
  - Check network connectivity with `ping`
  - Ensure correct topic names and message types
  - Use `ros2 topic list` and `ros2 node info <node_name>` for debugging
- **Debugging Commands**:
  ```bash
  # Check topic connections
  ros2 topic list
  ros2 topic info /topic_name
  ros2 node info <node_name>
  # Check network configuration
  ros2 daemon status
  # Verify domain ID
  echo $ROS_DOMAIN_ID
  ```

#### Problem: Message Loss in Topics
- **Symptoms**: Missing messages, intermittent data, performance degradation
- **Root Causes**:
  - Inappropriate QoS settings (BEST_EFFORT when RELIABLE needed)
  - Insufficient queue depth
  - Network congestion
  - High-frequency publishing overwhelming subscribers
- **Solutions**:
  - Adjust QoS profiles for reliability needs
  - Increase queue depth appropriately
  - Throttle message publishing rate
  - Use appropriate transport protocols
- **Debugging**:
  ```bash
  # Check message rates
  ros2 topic hz /topic_name
  # Monitor bandwidth usage
  ros2 topic bw /topic_name
  # Check for dropped messages
  ros2 topic echo /topic_name --field header.stamp
  ```

### 2. Service Communication Failures

#### Problem: Service Call Timeouts
- **Symptoms**: Service calls hang, timeout errors, unresponsive services
- **Root Causes**:
  - Service server not running or crashed
  - Network latency issues in distributed systems
  - Service callbacks taking too long to execute
  - Threading issues in service callbacks
- **Solutions**:
  - Verify service server is running with `ros2 service list`
  - Implement timeout handling in clients
  - Optimize service callback execution time
  - Use asynchronous service calls when appropriate
- **Debugging**:
  ```bash
  # Check available services
  ros2 service list
  ros2 service info /service_name
  # Test service availability
  ros2 service call /service_name srv_type "{field: value}"
  ```

#### Problem: Service Call Blocking
- **Symptoms**: Node hangs, unresponsive UI, deadlock situations
- **Root Causes**:
  - Synchronous service calls in main thread
  - Long-running service callbacks
  - Deadlock between service calls and subscriptions
- **Solutions**:
  - Use asynchronous service calls
  - Move service calls to separate threads
  - Implement proper timeout mechanisms
  - Use callback groups to prevent deadlocks

### 3. Action Communication Failures

#### Problem: Action Goal Rejection
- **Symptoms**: Goals rejected immediately, action server not accepting goals
- **Root Causes**:
  - Goal callback rejecting all goals
  - Action server in busy state
  - Invalid goal parameters
  - Resource constraints preventing goal acceptance
- **Solutions**:
  - Check goal callback logic
  - Verify goal validity before sending
  - Ensure action server is in proper state
  - Monitor resource usage
- **Debugging**:
  ```python
  # Check goal response
  goal_handle = await self._action_client.send_goal_async(goal_msg)
  if not goal_handle.accepted:
      self.get_logger().error('Goal was rejected by server')
  ```

#### Problem: Action Feedback Issues
- **Symptoms**: No feedback received, feedback delayed, feedback inconsistent
- **Root Causes**:
  - Feedback not published properly by server
  - QoS mismatch between client and server
  - Network issues in distributed systems
  - Feedback rate too high for processing
- **Solutions**:
  - Verify feedback publishing in action server
  - Match QoS profiles between client and server
  - Adjust feedback publishing frequency
  - Check network connectivity

### 4. Quality of Service (QoS) Issues

#### Problem: QoS Profile Mismatches
- **Symptoms**: No communication despite topic discovery, intermittent message delivery
- **Root Causes**:
  - Incompatible reliability policies (RELIABLE vs BEST_EFFORT)
  - Incompatible durability policies (TRANSIENT_LOCAL vs VOLATILE)
  - History policy conflicts
  - Deadline or lifespan violations
- **Solutions**:
  - Ensure matching QoS profiles between publishers and subscribers
  - Use compatible policies for distributed systems
  - Test QoS combinations thoroughly
- **Debugging**:
  ```bash
  # Check detailed QoS information
  ros2 topic info -v /topic_name
  # Verify QoS compatibility
  ros2 doctor
  ```

#### Problem: Resource Exhaustion with QoS
- **Symptoms**: Memory leaks, performance degradation, system crashes
- **Root Causes**:
  - Large history depth accumulating messages
  - TRANSIENT_LOCAL storing excessive historical data
  - Inappropriate deadline/lifespan settings
- **Solutions**:
  - Use appropriate history depth (KEEP_LAST with small depth for high-frequency data)
  - Choose VOLATILE durability for non-critical data
  - Monitor memory usage and adjust QoS accordingly

### 5. Parameter System Failures

#### Problem: Parameter Validation Failures
- **Symptoms**: Nodes fail to start, parameter setting rejected, unexpected behavior
- **Root Causes**:
  - Parameter validation callbacks rejecting valid changes
  - Invalid parameter types or values
  - Missing required parameters
  - Race conditions in parameter setting
- **Solutions**:
  - Implement robust parameter validation
  - Provide sensible default values
  - Use parameter descriptors for validation
  - Handle parameter callbacks properly
- **Debugging**:
  ```bash
  # Check parameters
  ros2 param list <node_name>
  ros2 param get <node_name> <param_name>
  ros2 param set <node_name> <param_name> <value>
  ```

#### Problem: Parameter Synchronization Issues
- **Symptoms**: Inconsistent parameter values across nodes, race conditions
- **Root Causes**:
  - Multiple nodes modifying same parameters simultaneously
  - Parameters changing during critical operations
  - Network delays in distributed parameter updates
- **Solutions**:
  - Use atomic parameter updates when needed
  - Implement proper synchronization
  - Consider parameter server for shared parameters

### 6. Node Lifecycle Issues

#### Problem: Node Initialization Failures
- **Symptoms**: Nodes fail to start, initialization errors, resource allocation failures
- **Root Causes**:
  - Missing dependencies or libraries
  - Insufficient system resources (memory, ports)
  - Invalid configuration files
  - Permission issues
- **Solutions**:
  - Verify all dependencies are installed
  - Check system resources
  - Validate configuration files
  - Ensure proper file permissions
- **Debugging**:
  ```bash
  # Check node startup
  ros2 run <package> <executable> --ros-args --log-level debug
  # Check system resources
  free -h
  df -h
  ```

#### Problem: Node Shutdown Issues
- **Symptoms**: Nodes don't shut down cleanly, resource leaks, zombie processes
- **Root Causes**:
  - Improper cleanup in node destruction
  - Threads not properly joined
  - Timers or callbacks not canceled
  - External resource handles not released
- **Solutions**:
  - Implement proper cleanup in destroy_node()
  - Cancel all timers and callbacks
  - Join all threads before shutdown
  - Release external resources

### 7. Memory Management Issues

#### Problem: Memory Leaks in Publishers/Subscribers
- **Symptoms**: Gradually increasing memory usage, eventual system slowdown
- **Root Causes**:
  - Publishers with large history queues
  - Unreleased message objects
  - Circular references in callbacks
  - Inappropriate QoS settings
- **Solutions**:
  - Monitor memory usage with tools like `htop`
  - Use appropriate QoS history settings
  - Implement proper cleanup
  - Check for circular references
- **Debugging**:
  ```bash
  # Monitor memory usage
  watch -n 1 'ps aux | grep ros2'
  # Use memory profiling tools
  valgrind --tool=memcheck ros2 run ...
  ```

#### Problem: Memory Allocation in Real-time Loops
- **Symptoms**: Timing violations, inconsistent control performance
- **Root Causes**:
  - Dynamic memory allocation in control loops
  - Garbage collection pauses (in Python)
  - Large message copies in tight loops
- **Solutions**:
  - Pre-allocate memory pools
  - Use object recycling patterns
  - Minimize message copying
  - Consider lock-free data structures

### 8. Distributed System Issues

#### Problem: Network Partitioning
- **Symptoms**: Partial communication, inconsistent state, nodes disappearing
- **Root Causes**:
  - Network segmentation
  - Firewall blocking DDS traffic
  - Multicast configuration issues
  - Network congestion
- **Solutions**:
  - Configure firewalls for DDS ports
  - Use unicast discovery if multicast fails
  - Implement network resilience strategies
- **Debugging**:
  ```bash
  # Check network connectivity
  ping <robot_ip>
  # Check firewall settings
  sudo ufw status
  # Monitor network traffic
  netstat -tuln | grep 11811  # Default DDS port
  ```

#### Problem: Clock Synchronization Issues
- **Symptoms**: Timestamp inconsistencies, timing errors, incorrect sensor fusion
- **Root Causes**:
  - Different clock sources across nodes
  - Clock drift in distributed systems
  - Mixed use of system and simulation time
- **Solutions**:
  - Use NTP for clock synchronization
  - Implement proper simulation time handling
  - Use synchronized timestamps where needed
- **Debugging**:
  ```bash
  # Check system time
  timedatectl status
  # Monitor clock differences
  ros2 topic echo /clock  # if using simulation time
  ```

### 9. Security-Related Failures

#### Problem: Authentication Failures
- **Symptoms**: Nodes unable to communicate due to security configuration
- **Root Causes**:
  - Incorrect certificate configuration
  - Mismatched security policies
  - Certificate expiration
- **Solutions**:
  - Verify certificate paths and permissions
  - Check security policy files
  - Use `ros2 security generate` for certificate generation
- **Debugging**:
  ```bash
  # Check security configuration
  ros2 security verify <policy_file>
  # Monitor security logs
  ros2 run security_test security_logger
  ```

### 10. Debugging Tools and Techniques

#### ROS 2 Diagnostic Tools
```python
#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from diagnostic_msgs.msg import DiagnosticArray, DiagnosticStatus, KeyValue
from std_msgs.msg import Header
import psutil
import time

class DiagnosticNode(Node):
    def __init__(self):
        super().__init__('diagnostic_node')

        # Publisher for diagnostic information
        self.diag_pub = self.create_publisher(DiagnosticArray, '/diagnostics', 10)

        # Timer for diagnostics
        self.diag_timer = self.create_timer(1.0, self.publish_diagnostics)

        self.get_logger().info('Diagnostic node started')

    def publish_diagnostics(self):
        """Publish system diagnostic information"""
        diag_array = DiagnosticArray()
        diag_array.header.stamp = self.get_clock().now().to_msg()

        # CPU diagnostic
        cpu_diag = DiagnosticStatus()
        cpu_diag.name = 'CPU Usage'
        cpu_percent = psutil.cpu_percent()
        cpu_diag.level = DiagnosticStatus.WARN if cpu_percent > 80 else DiagnosticStatus.OK
        cpu_diag.message = f'CPU usage: {cpu_percent}%'
        cpu_diag.values = [
            KeyValue(key='CPU Percent', value=str(cpu_percent)),
            KeyValue(key='Status', value='OK' if cpu_percent <= 80 else 'HIGH')
        ]

        # Memory diagnostic
        mem_diag = DiagnosticStatus()
        mem = psutil.virtual_memory()
        mem_diag.name = 'Memory Usage'
        mem_diag.level = DiagnosticStatus.WARN if mem.percent > 85 else DiagnosticStatus.OK
        mem_diag.message = f'Memory usage: {mem.percent}%'
        mem_diag.values = [
            KeyValue(key='Memory Percent', value=str(mem.percent)),
            KeyValue(key='Available MB', value=str(int(mem.available / 1024 / 1024)))
        ]

        # ROS 2 specific diagnostics
        ros_diag = DiagnosticStatus()
        ros_diag.name = 'ROS Communication'
        ros_diag.level = DiagnosticStatus.OK
        ros_diag.message = 'All topics connected'
        # In a real system, you would check actual connection status

        diag_array.status = [cpu_diag, mem_diag, ros_diag]
        self.diag_pub.publish(diag_array)

def main(args=None):
    rclpy.init(args=args)
    node = DiagnosticNode()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        node.get_logger().info('Shutting down diagnostic node...')
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
```

#### Logging and Monitoring
```python
#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from std_msgs.msg import String
import traceback
import sys

class DebuggingNode(Node):
    def __init__(self):
        super().__init__('debugging_node')

        # Create publisher for debug messages
        self.debug_pub = self.create_publisher(String, 'debug_output', 10)

        # Timer for debug operations
        self.debug_timer = self.create_timer(0.1, self.debug_operation)

        self.iteration_count = 0
        self.get_logger().info('Debugging node initialized')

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
            self.debug_pub.publish(msg)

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
        self.debug_pub.publish(error_msg)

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
3. **Check Service Availability**: `ros2 service list` and `ros2 service info`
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
ros2 run <pkg> <exec> --ros-args --log-level debug  # Debug logging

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

# Action debugging
ros2 action list              # List all actions
ros2 action info <action>     # Detailed action information
ros2 action send_goal <action> <type> <goal>  # Send action goal

# Parameter debugging
ros2 param list <node>        # List node parameters
ros2 param get <node> <param> # Get parameter value
ros2 param set <node> <param> <value>  # Set parameter value
ros2 param dump <node>        # Save all parameters to file
```

Understanding these failure modes and having appropriate debugging techniques is essential for developing robust ROS 2 systems that can operate reliably in real-world environments.