COMPONENT_INFO = {
    "Chassis": {
        "Purpose": [
            "The chassis is the main frame that supports the robot and connects its major parts.",
            "It carries the wheels, battery and sensors so they can work as a single system.",
            "The shape of the frame influences how stable the robot is when moving or turning.",
            "A sturdy chassis can also protect delicate electronics from bumps and vibration."
        ],
        "How it works": [
            "The frame holds different components in place using supports, screws or brackets.",
            "It spreads their weight across the robot so no single side becomes too heavy.",
            "A low center of gravity can help a wheeled robot stay balanced during turns.",
            "Engineers choose the chassis dimensions to fit the robot's intended environment."
        ],
        "In RoboForge": [
            "Every robot built in RoboForge starts with a chassis as its permanent base.",
            "The chassis is always installed, so users cannot remove it from the robot.",
            "You can select its card to see its current status and open this information.",
            "Other components can be installed or removed while the chassis stays in place."
        ],
        "Did you know?": [
            "Robot frames are often made from aluminum, plastic or lightweight composites.",
            "An oversized chassis may make narrow corridors harder for a robot to navigate.",
            "Placing heavy components near the center can improve a robot's overall balance.",
            "Some real robots use flexible suspension to handle bumps and uneven terrain."
        ]
    },

    "Wheels": {
        "Purpose": [
            "Wheels let mobile robots travel over the ground without lifting their bodies.",
            "They turn the motor's rotation into movement across a floor or other surface.",
            "Good traction helps the robot accelerate, stop and change direction reliably.",
            "Wheel size and material are chosen according to the terrain the robot must cross."
        ],
        "How it works": [
            "An electric motor turns an axle, which causes the connected wheel to rotate.",
            "Friction between the tire and the ground pushes the robot in the other direction.",
            "Many robots steer by rotating their left and right wheels at different speeds.",
            "If the ground is slippery, the wheels may spin without moving the robot much."
        ],
        "In RoboForge": [
            "The Builder lets you install or remove the wheels as one robot component.",
            "Their status changes between INSTALLED and AVAILABLE when you use the buttons.",
            "This choice is saved in the robot configuration and displayed in Properties.",
            "The configuration also stores motor power, but wheel dimensions are not set yet."
        ],
        "Did you know?": [
            "A larger wheel travels farther with every full rotation than a smaller wheel.",
            "Soft rubber tires often grip smooth floors better than hard plastic wheels.",
            "Mecanum wheels use angled rollers so a robot can also move sideways.",
            "Different wheel designs trade off speed, grip, precision and obstacle clearance."
        ]
    },

    "Battery": {
        "Purpose": [
            "The battery stores electrical energy that a mobile robot can use while moving.",
            "It can supply power to motors, sensors, lights and electronic control boards.",
            "With a battery, a robot does not need to remain connected to a wall outlet.",
            "The battery must provide enough energy and suitable voltage for its hardware."
        ],
        "How it works": [
            "Chemical reactions inside battery cells make electrical energy available.",
            "When the circuit is connected, current can flow to components that need power.",
            "During use, the battery gradually loses charge and must eventually be recharged.",
            "Real robots often monitor battery voltage to avoid shutting down unexpectedly."
        ],
        "In RoboForge": [
            "You can install or remove the battery using the controls in the Builder.",
            "The selected status is kept in the robot configuration as a true or false value.",
            "Properties shows whether the battery is currently INSTALLED or AVAILABLE.",
            "Battery capacity and live charge percentage are not adjustable in this version."
        ],
        "Did you know?": [
            "Battery capacity is often listed in milliampere-hours, abbreviated as mAh.",
            "Actual operating time depends on how much electricity the robot consumes.",
            "A bigger battery can last longer, but its extra weight may affect movement.",
            "Lithium-ion batteries are popular because they store much energy for their size."
        ]
    },

    "Front Sensor": {
        "Purpose": [
            "A front sensor helps a robot notice objects positioned in the direction it faces.",
            "It provides information that a control program can use to react to obstacles.",
            "Distance measurements can help a robot slow down, stop or choose another route.",
            "Sensors are essential when a robot must make decisions using its surroundings."
        ],
        "How it works": [
            "A distance sensor sends or receives signals to estimate how far an object is.",
            "Ultrasonic sensors time returning sound echoes to calculate a measured distance.",
            "Infrared sensors use light, while other devices may use lasers or cameras.",
            "Measurements are not perfect and can change with object shape or material."
        ],
        "In RoboForge": [
            "The front sensor is an optional component that you can install or remove.",
            "Its status is stored in the robot configuration and shown in the Builder.",
            "You can select its card to read about its role in obstacle detection.",
            "Specific sensor type and detection range are not configurable in this version."
        ],
        "Did you know?": [
            "Ultrasonic sensors use sound frequencies that are too high for humans to hear.",
            "Dark or shiny surfaces can affect some optical distance sensors differently.",
            "Some robots combine several sensors to reduce errors from a single measurement.",
            "A sensor measures its environment, but software decides what to do with the data."
        ]
    },

    "Gripper": {
        "Purpose": [
            "A gripper allows a robot to grab, hold and release objects.",
            "It acts as a mechanical hand attached to the robot's body.",
            "Grippers are useful for transporting objects from one place to another.",
            "Their design depends on the shape, weight and size of the objects."
        ],
        "How it works": [
            "A gripper usually has two or more fingers that move toward each other.",
            "A motor or actuator opens and closes the fingers when commanded.",
            "The fingers apply enough force to hold an object without dropping it.",
            "Releasing the object involves opening the fingers again."
        ],
        "In RoboForge": [
            "The gripper is an optional component that can be installed in Builder.",
            "You can select it, drag it into the workspace or remove it from the robot.",
            "The Builder displays the gripper in its open position when installed.",
            "Object grabbing and releasing will be connected during simulation integration."
        ],
        "Did you know?": [
            "Industrial robots use grippers to move products on assembly lines.",
            "Some grippers use suction cups instead of mechanical fingers.",
            "Soft robotic grippers can hold delicate objects such as fruit or glass.",
            "Advanced grippers use sensors to control how tightly they hold objects."
        ]
    }
}