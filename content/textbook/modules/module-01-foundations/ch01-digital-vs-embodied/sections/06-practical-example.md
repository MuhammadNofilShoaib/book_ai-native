# Practical Example

## Comparing Digital AI vs. Embodied Intelligence: Object Recognition

### Digital AI Approach: Static Image Classification

Let's examine a traditional digital AI approach to object recognition:

#### Digital AI Implementation
```python
#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from std_msgs.msg import String
from cv_bridge import CvBridge
import cv2
import numpy as np

class DigitalObjectClassifier(Node):
    def __init__(self):
        super().__init__('digital_object_classifier')
        self.subscription = self.create_subscription(
            Image,
            'input_image',
            self.image_callback,
            10)
        self.publisher = self.create_publisher(String, 'classification_result', 10)
        self.bridge = CvBridge()

    def image_callback(self, msg):
        # Convert ROS Image message to OpenCV format
        cv_image = self.bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')

        # Process image (in this example, we'll just detect basic shapes)
        result = self.classify_image(cv_image)

        # Publish result
        result_msg = String()
        result_msg.data = result
        self.publisher.publish(result_msg)
        self.get_logger().info(f'Classified image as: {result}')

    def classify_image(self, image):
        # Simple example: classify based on dominant color or shape
        # In a real system, this would use a trained ML model
        hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)

        # Calculate dominant color
        dominant_color = np.mean(hsv, axis=(0,1))

        if dominant_color[0] < 30:  # Red range
            return "Red object detected"
        elif dominant_color[0] < 90:  # Green range
            return "Green object detected"
        elif dominant_color[0] < 150:  # Blue range
            return "Blue object detected"
        else:
            return "Unknown object"

def main(args=None):
    rclpy.init(args=args)
    classifier = DigitalObjectClassifier()

    try:
        rclpy.spin(classifier)
    except KeyboardInterrupt:
        pass
    finally:
        classifier.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
```

### Embodied Intelligence Approach: Interactive Object Recognition

Now let's see how an embodied approach would handle the same task:

#### Embodied Intelligence Implementation
```python
#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image, LaserScan
from geometry_msgs.msg import Twist, Point
from std_msgs.msg import String
from cv_bridge import CvBridge
import cv2
import numpy as np
import math

class EmbodiedObjectRecognizer(Node):
    def __init__(self):
        super().__init__('embodied_object_recognizer')

        # Subscribe to multiple sensors
        self.image_subscription = self.create_subscription(
            Image,
            'camera/image_raw',
            self.image_callback,
            10)

        self.scan_subscription = self.create_subscription(
            LaserScan,
            'scan',
            self.scan_callback,
            10)

        # Publish commands to move robot
        self.cmd_vel_publisher = self.create_publisher(Twist, 'cmd_vel', 10)

        # Publish recognition results
        self.result_publisher = self.create_publisher(String, 'object_recognition_result', 10)

        self.bridge = CvBridge()
        self.scan_data = None
        self.target_object = None
        self.robot_state = "searching"  # searching, approaching, analyzing

        # Timer for control loop
        self.timer = self.create_timer(0.1, self.control_loop)

    def image_callback(self, msg):
        # Process image to detect objects
        cv_image = self.bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')
        detected_objects = self.detect_objects(cv_image)

        if detected_objects and self.robot_state == "searching":
            # Found an object, now approach it
            self.target_object = detected_objects[0]  # Take first detected object
            self.robot_state = "approaching"
            self.get_logger().info(f'Detected object: {self.target_object["type"]} at {self.target_object["position"]}')

    def scan_callback(self, msg):
        self.scan_data = msg

    def control_loop(self):
        if self.robot_state == "searching":
            # Rotate to scan environment
            cmd = Twist()
            cmd.angular.z = 0.3  # Rotate slowly
            self.cmd_vel_publisher.publish(cmd)

        elif self.robot_state == "approaching" and self.target_object:
            if self.scan_data:
                # Navigate toward object while avoiding obstacles
                cmd = self.navigate_to_object()
                self.cmd_vel_publisher.publish(cmd)

                # Check if we're close enough to analyze
                if self.is_close_to_object():
                    self.robot_state = "analyzing"

        elif self.robot_state == "analyzing":
            # Stop and perform detailed analysis
            cmd = Twist()
            cmd.linear.x = 0.0
            cmd.angular.z = 0.0
            self.cmd_vel_publisher.publish(cmd)

            # Perform detailed analysis (in this example, we'll just publish the result)
            result_msg = String()
            result_msg.data = f"Analyzed object: {self.target_object['type']} at close range"
            self.result_publisher.publish(result_msg)
            self.get_logger().info(f'Analyzed object: {result_msg.data}')

            # Return to searching state
            self.robot_state = "searching"

    def detect_objects(self, image):
        # Simple object detection based on color and shape
        hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)

        # Detect red objects (simplified)
        lower_red = np.array([0, 50, 50])
        upper_red = np.array([10, 255, 255])
        mask_red = cv2.inRange(hsv, lower_red, upper_red)

        # Find contours
        contours, _ = cv2.findContours(mask_red, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        objects = []
        for contour in contours:
            if cv2.contourArea(contour) > 1000:  # Filter small objects
                # Calculate center of object in image
                M = cv2.moments(contour)
                if M["m00"] != 0:
                    cx = int(M["m10"] / M["m00"])
                    cy = int(M["m01"] / M["m00"])

                    objects.append({
                        'type': 'red_object',
                        'position': (cx, cy),
                        'contour': contour
                    })

        return objects

    def navigate_to_object(self):
        cmd = Twist()

        if not self.scan_data:
            return cmd

        # Simple navigation: move forward if clear, turn if blocked
        min_distance = min([r for r in self.scan_data.ranges if not math.isinf(r) and not math.isnan(r)])

        if min_distance > 0.8:  # Path is clear
            cmd.linear.x = 0.3  # Move forward
            # Add slight angular adjustment to center on object
            if self.target_object:
                img_center_x = 320  # Assuming 640x480 image
                obj_x = self.target_object['position'][0]
                error = obj_x - img_center_x
                cmd.angular.z = -error * 0.001  # Proportional control
        else:
            # Obstacle detected, turn
            cmd.angular.z = 0.5

        return cmd

    def is_close_to_object(self):
        # Check if we're close enough based on laser scan
        if not self.scan_data:
            return False

        min_distance = min([r for r in self.scan_data.ranges if not math.isinf(r) and not math.isnan(r)])
        return min_distance < 0.5  # Close enough at 0.5 meters

def main(args=None):
    rclpy.init(args=args)
    recognizer = EmbodiedObjectRecognizer()

    try:
        rclpy.spin(recognizer)
    except KeyboardInterrupt:
        pass
    finally:
        recognizer.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
```

### Launch File for Embodied Example

```xml
<launch>
  <!-- Camera node (simulated) -->
  <node pkg="gazebo_ros" exec="spawn_entity.py" name="camera_spawner"
        args="-entity camera -file $(find-pkg-share your_robot_description)/urdf/camera.urdf.xacro"/>

  <!-- Laser scanner node (simulated) -->
  <node pkg="gazebo_ros" exec="spawn_entity.py" name="lidar_spawner"
        args="-entity lidar -file $(find-pkg-share your_robot_description)/urdf/lidar.urdf.xacro"/>

  <!-- Our embodied object recognition node -->
  <node pkg="your_package" exec="embodied_object_recognizer" name="embodied_recognizer">
    <param name="robot_name" value="turtlebot3"/>
  </node>

  <!-- Robot controller -->
  <node pkg="your_package" exec="robot_controller" name="robot_controller"/>
</launch>
```

### Key Differences in the Practical Examples

#### 1. **Interaction Model**
- **Digital AI**: Passive processing of static input data
- **Embodied Intelligence**: Active interaction with environment through perception-action cycles

#### 2. **Temporal Considerations**
- **Digital AI**: Process data when available, no real-time constraints
- **Embodied Intelligence**: Continuous processing with real-time requirements

#### 3. **Feedback Integration**
- **Digital AI**: No feedback from output to influence future processing
- **Embodied Intelligence**: Actions affect environment, which influences future perceptions

#### 4. **Goal-Oriented Behavior**
- **Digital AI**: Goal is to process and classify input
- **Embodied Intelligence**: Goal is to achieve physical objectives in the environment

#### 5. **Uncertainty Handling**
- **Digital AI**: Handles uncertainty in input data through statistical methods
- **Embodied Intelligence**: Handles uncertainty in both perception and action execution

### Running the Examples

To run the digital AI example:
```bash
# Publish a static image
ros2 run image_publisher image_publisher_node --ros-args -p file_name:=/path/to/image.jpg -r image_raw:=input_image
ros2 run your_package digital_object_classifier
```

To run the embodied intelligence example:
```bash
# Launch in simulation environment
ros2 launch your_package embodied_object_recognition.launch.py
```

This practical example demonstrates how the same high-level task (object recognition) requires fundamentally different approaches when implemented in digital AI vs. embodied intelligence systems. The embodied approach integrates perception, planning, and action in a continuous loop, while the digital approach processes data in a feed-forward manner.