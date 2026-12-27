# Standalone Python client

Use the same Python API from an experiment outside the mTMS checkout. The client
needs ROS 2 Jazzy. It does not need MATLAB, Docker or the hardware drivers.
The host still runs the usual mTMS services, including its waveform dependencies.

## Install

Use a dedicated [Miniforge](https://github.com/conda-forge/miniforge) environment.
Run these commands in a Miniforge prompt on Windows or a terminal on Linux or macOS.

```sh
conda create -n mtms-client --override-channels -c conda-forge -c robostack-jazzy python=3.12 pip ros-jazzy-ros-base ros-jazzy-rmw-cyclonedds-cpp
conda activate mtms-client
```

Choose a wheel matching the host's interface revision from
[GitHub Releases](https://github.com/connect2brain/mtms/releases).
Build targets are Windows x64, Ubuntu 24.04 x64 and experimentally macOS
on Apple Silicon. For a manual build, download and unzip the matching workflow
artifact. Install inside the activated environment, without a second virtualenv.
Do not source another mTMS workspace in this shell.

```sh
python -m pip install --no-index --find-links . mtms-api
python -I -c "from mtms_api import MTMSApi; from MTMSApi import MTMSApi as Legacy; assert Legacy is MTMSApi"
```

Run the first command in the directory containing the downloaded wheel.
Alternatively, pin the asset URL in your experiment's `pyproject.toml`.
Replace the example version and filenames with actual release assets.

```toml
[project]
name = "my-experiment"
version = "0.1.0"
requires-python = ">=3.12,<3.13"
dependencies = [
  "mtms-api @ https://github.com/connect2brain/mtms/releases/download/mtms-api-v0.1.0/mtms_api-0.1.0-cp312-cp312-win_amd64.whl ; sys_platform == 'win32' and platform_machine == 'AMD64'",
  "mtms-api @ https://github.com/connect2brain/mtms/releases/download/mtms-api-v0.1.0/mtms_api-0.1.0-cp312-cp312-linux_x86_64.whl ; sys_platform == 'linux' and platform_machine == 'x86_64'",
  "mtms-api @ https://github.com/connect2brain/mtms/releases/download/mtms-api-v0.1.0/mtms_api-0.1.0-cp312-cp312-macosx_15_0_arm64.whl ; sys_platform == 'darwin' and platform_machine == 'arm64'",
]
```

Install the experiment with `python -m pip install -e .` in the same environment.

## Check discovery without sending commands

Start with an isolated simulator network. Match the simulator's domain
(42 is an example). On the host, the mTMS environment must allow subnet
discovery. A shared domain does not authenticate clients.

```sh
conda env config vars set ROS_DOMAIN_ID=42 ROS_AUTOMATIC_DISCOVERY_RANGE=SUBNET RMW_IMPLEMENTATION=rmw_cyclonedds_cpp
conda deactivate
conda activate mtms-client
ros2 topic list
ros2 service list
```

Check for `/mtms/device/system_state` and `/mtms/device/events/request`.
To confirm message delivery, run this read-only check from your project.

```python
import rclpy
from mtms_api import MTMSApi
from mtms_device_interfaces.msg import SystemState

rclpy.init()
node = rclpy.create_node("mtms_connection_check")
try:
    messages = []
    node.create_subscription(SystemState, "/mtms/device/system_state", messages.append, 1)
    rclpy.spin_once(node, timeout_sec=10)
    print("Received system state" if messages else "No state received")
finally:
    node.destroy_node()
    rclpy.shutdown()
```

In a separate process with the full stack running, use `api = MTMSApi()`
as in the [Python API examples](../rst/python-api.rst). Construction waits
for all services, including experiment and EEG services. The standalone
simulator alone cannot satisfy that startup sequence.

## Maintainers

The Python API wheels workflow builds the interfaces from the same commit
as the API. To build artifacts on demand, select **Actions → Python API wheels
→ Run workflow** and choose a branch. Publishing a GitHub release tagged
`mtms-api-vX.Y.Z` attaches the wheels to that release after all builds pass.
The workflow never publishes to PyPI.
