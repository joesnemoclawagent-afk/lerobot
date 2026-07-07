#!/usr/bin/env python

# Copyright 2026 The HuggingFace Inc. team. All rights reserved.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

from unittest.mock import MagicMock, patch

from lerobot.robots import make_robot_from_config
from lerobot.robots.so_follower import EA100Follower, EA100FollowerConfig, EV101Follower, EV101FollowerConfig
from lerobot.teleoperators import make_teleoperator_from_config
from lerobot.teleoperators.so_leader import EA100Leader, EA100LeaderConfig, EV101Leader, EV101LeaderConfig

EV101_MOTOR_IDS = {
    "shoulder_pan": 1,
    "shoulder_lift": 2,
    "shoulder_roll": 3,
    "elbow_flex": 4,
    "forearm_roll": 5,
    "wrist_flex": 6,
    "wrist_roll": 7,
    "gripper": 8,
}


def _bus_side_effect(*_args, **kwargs):
    bus = MagicMock(name="FeetechBusMock")
    bus.motors = kwargs["motors"]
    bus.is_connected = False
    return bus


def test_ev101_follower_motor_map_matches_openarm_mini_eight_dof():
    with patch("lerobot.robots.so_follower.so_follower.FeetechMotorsBus", side_effect=_bus_side_effect):
        robot = EV101Follower(EV101FollowerConfig(port="/dev/null"))

    assert list(robot.bus.motors) == list(EV101_MOTOR_IDS)
    assert {name: motor.id for name, motor in robot.bus.motors.items()} == EV101_MOTOR_IDS


def test_ev101_leader_motor_map_matches_follower():
    with patch("lerobot.teleoperators.so_leader.so_leader.FeetechMotorsBus", side_effect=_bus_side_effect):
        leader = EV101Leader(EV101LeaderConfig(port="/dev/null"))

    assert list(leader.bus.motors) == list(EV101_MOTOR_IDS)
    assert {name: motor.id for name, motor in leader.bus.motors.items()} == EV101_MOTOR_IDS


def test_ev101_configs_are_registered_for_factory_creation():
    with (
        patch("lerobot.robots.so_follower.so_follower.FeetechMotorsBus", side_effect=_bus_side_effect),
        patch("lerobot.teleoperators.so_leader.so_leader.FeetechMotorsBus", side_effect=_bus_side_effect),
    ):
        robot = make_robot_from_config(EV101FollowerConfig(port="/dev/null"))
        leader = make_teleoperator_from_config(EV101LeaderConfig(port="/dev/null"))

    assert isinstance(robot, EV101Follower)
    assert isinstance(leader, EV101Leader)


def test_ea100_aliases_remain_backward_compatible():
    with (
        patch("lerobot.robots.so_follower.so_follower.FeetechMotorsBus", side_effect=_bus_side_effect),
        patch("lerobot.teleoperators.so_leader.so_leader.FeetechMotorsBus", side_effect=_bus_side_effect),
    ):
        robot = make_robot_from_config(EA100FollowerConfig(port="/dev/null"))
        leader = make_teleoperator_from_config(EA100LeaderConfig(port="/dev/null"))

    assert isinstance(robot, EA100Follower)
    assert isinstance(leader, EA100Leader)
    assert {name: motor.id for name, motor in robot.bus.motors.items()} == EV101_MOTOR_IDS
    assert {name: motor.id for name, motor in leader.bus.motors.items()} == EV101_MOTOR_IDS
