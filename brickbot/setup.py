"""Configure Brickbot python package."""

from setuptools import find_packages, setup

package_name = "brickbot"

setup(
    name=package_name,
    version="0.0.0",
    packages=find_packages(exclude=["test"]),
    data_files=[
        ("share/ament_index/resource_index/packages", ["resource/" + package_name]),
        (
            "share/" + package_name + "/urdf",
            ["urdf/robot.urdf.xacro", "urdf/macros.xacro"],
        ),
        (
            "share/" + package_name + "/launch",
            [
                "launch/show_robot.launch.py",
                "launch/catcher.launch.xml",
                "launch/demo.launch.xml",
            ],
        ),
        (
            "share/" + package_name + "/config",
            ["config/view_robot.rviz", "config/robot.yaml", "config/simulation.yaml"],
        ),
    ],
    package_data={"": ["py.typed"]},
    install_requires=["setuptools"],
    zip_safe=True,
    maintainer="tylermoran",
    maintainer_email="tmoran360@gmail.com",
    description="TODO: Package description",
    license="TODO: License declaration",
    extras_require={
        "test": [
            "pytest",
        ],
    },
    entry_points={
        "console_scripts": [
            "simulation = brickbot.simulation:main",
            "catcher = brickbot.catcher:main",
            "controller = brickbot.controller:main",
            "demo = brickbot.demo:main",
        ],
    },
)
