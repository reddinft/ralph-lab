#!/usr/bin/env python3
# Auto-generated HumanEval tests
import pytest
import sys, os
sys.path.insert(0, os.path.dirname(__file__))

# Import solution — try solution.py first
try:
    from solution import *
except ImportError:
    pass

# === HumanEval/20 ===


METADATA = {
    'author': 'jt',
    'dataset': 'test'
}


def check_humaneval_20(candidate):
    assert candidate([1.0, 2.0, 3.9, 4.0, 5.0, 2.2]) == (3.9, 4.0)
    assert candidate([1.0, 2.0, 5.9, 4.0, 5.0]) == (5.0, 5.9)
    assert candidate([1.0, 2.0, 3.0, 4.0, 5.0, 2.2]) == (2.0, 2.2)
    assert candidate([1.0, 2.0, 3.0, 4.0, 5.0, 2.0]) == (2.0, 2.0)
    assert candidate([1.1, 2.2, 3.1, 4.1, 5.1]) == (2.2, 3.1)

def test_find_closest_elements_humaneval():
    check_humaneval_20(find_closest_elements)

# === HumanEval/21 ===


METADATA = {
    'author': 'jt',
    'dataset': 'test'
}


def check_humaneval_21(candidate):
    assert candidate([2.0, 49.9]) == [0.0, 1.0]
    assert candidate([100.0, 49.9]) == [1.0, 0.0]
    assert candidate([1.0, 2.0, 3.0, 4.0, 5.0]) == [0.0, 0.25, 0.5, 0.75, 1.0]
    assert candidate([2.0, 1.0, 5.0, 3.0, 4.0]) == [0.25, 0.0, 1.0, 0.5, 0.75]
    assert candidate([12.0, 11.0, 15.0, 13.0, 14.0]) == [0.25, 0.0, 1.0, 0.5, 0.75]

def test_rescale_to_unit_humaneval():
    check_humaneval_21(rescale_to_unit)

# === HumanEval/22 ===


METADATA = {
    'author': 'jt',
    'dataset': 'test'
}


def check_humaneval_22(candidate):
    assert candidate([]) == []
    assert candidate([4, {}, [], 23.2, 9, 'adasd']) == [4, 9]
    assert candidate([3, 'c', 3, 3, 'a', 'b']) == [3, 3, 3]

def test_filter_integers_humaneval():
    check_humaneval_22(filter_integers)

# === HumanEval/23 ===


METADATA = {
    'author': 'jt',
    'dataset': 'test'
}


def check_humaneval_23(candidate):
    assert candidate('') == 0
    assert candidate('x') == 1
    assert candidate('asdasnakj') == 9

def test_strlen_humaneval():
    check_humaneval_23(strlen)

# === HumanEval/24 ===


METADATA = {
    'author': 'jt',
    'dataset': 'test'
}


def check_humaneval_24(candidate):
    assert candidate(3) == 1
    assert candidate(7) == 1
    assert candidate(10) == 5
    assert candidate(100) == 50
    assert candidate(49) == 7

def test_largest_divisor_humaneval():
    check_humaneval_24(largest_divisor)
