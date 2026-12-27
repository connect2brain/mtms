"""Bundle a merged colcon interface install with the existing Python API."""

import os
import sys
import sysconfig
from pathlib import Path

from packaging.tags import sys_tags
from packaging.version import Version
from wheel.wheelfile import WheelFile


def build(prefix, version):
    api = Path(__file__).parent
    tag = next(sys_tags())
    # These libraries depend on the activated ROS environment, not a manylinux ABI.
    if sys.platform == "linux":
        tag = f"{tag.interpreter}-{tag.abi}-{sysconfig.get_platform().replace('-', '_')}"
    name = f"mtms_api-{version}"
    info = f"{name}.dist-info"
    windows = sys.platform == "win32"
    lib = "bin" if windows else "lib"
    target = "Library/bin" if windows else "lib"
    libraries = list((prefix / lib).glob("*__rosidl*.dll" if windows else "*__rosidl*.so"))
    if sys.platform == "darwin":
        libraries = list((prefix / lib).glob("*__rosidl*.dylib"))
    packages = list(prefix.glob("**/site-packages/mtms_*_interfaces"))
    if not libraries or not packages:
        raise ValueError(f"No compiled ROS interfaces in {prefix}")

    Path("dist").mkdir(exist_ok=True)
    with WheelFile(f"dist/{name}-{tag}.whl", "w") as wheel:
        for module in ("mtms_api", "MTMSApi", "MTMSApiNode", "MTMSApiPrinter", "ExperimentHandler"):
            wheel.write(api / f"{module}.py", f"{module}.py")
        wheel.write(api / "util/bcolors.py", "util/bcolors.py")
        for package in packages:
            for path in package.rglob("*"):
                if path.suffix in {".py", ".so", ".pyd", ".dylib"}:
                    wheel.write(path, path.relative_to(package.parent).as_posix())
        for path in libraries:
            wheel.write(path, f"{name}.data/data/{target}/{path.name}")
        wheel.write(api.parents[1] / "LICENSE", f"{info}/LICENSE")
        wheel.writestr(f"{info}/METADATA", f"Metadata-Version: 2.1\nName: mtms-api\nVersion: {version}\n")
        wheel.writestr(f"{info}/WHEEL", f"Wheel-Version: 1.0\nGenerator: mtms\nRoot-Is-Purelib: false\nTag: {tag}\n")


if __name__ == "__main__":
    build(Path(sys.argv[1]), Version(os.environ["MTMS_VERSION"].removeprefix("mtms-api-v")))
