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

# === HumanEval/45 ===


METADATA = {}


def check_humaneval_45(candidate):
    assert candidate(5, 3) == 7.5
    assert candidate(2, 2) == 2.0
    assert candidate(10, 8) == 40.0

def test_triangle_area_humaneval():
    check_humaneval_45(triangle_area)

# === HumanEval/46 ===


METADATA = {}


def check_humaneval_46(candidate):
    assert candidate(5) == 4
    assert candidate(8) == 28
    assert candidate(10) == 104
    assert candidate(12) == 386

def test_fib4_humaneval():
    check_humaneval_46(fib4)

# === HumanEval/47 ===


METADATA = {}


def check_humaneval_47(candidate):
    assert candidate([3, 1, 2, 4, 5]) == 3
    assert candidate([-10, 4, 6, 1000, 10, 20]) == 8.0
    assert candidate([5]) == 5
    assert candidate([6, 5]) == 5.5
    assert candidate([8, 1, 3, 9, 9, 2, 7]) == 7

def test_median_humaneval():
    check_humaneval_47(median)

# === HumanEval/48 ===


METADATA = {}


def check_humaneval_48(candidate):
    assert candidate('') == True
    assert candidate('aba') == True
    assert candidate('aaaaa') == True
    assert candidate('zbcd') == False
    assert candidate('xywyx') == True
    assert candidate('xywyz') == False
    assert candidate('xywzx') == False

def test_is_palindrome_humaneval():
    check_humaneval_48(is_palindrome)

# === HumanEval/49 ===


METADATA = {}


def check_humaneval_49(candidate):
    assert candidate(3, 5) == 3
    assert candidate(1101, 101) == 2
    assert candidate(0, 101) == 1
    assert candidate(3, 11) == 8
    assert candidate(100, 101) == 1
    assert candidate(30, 5) == 4
    assert candidate(31, 5) == 3

def test_modp_humaneval():
    check_humaneval_49(modp)
