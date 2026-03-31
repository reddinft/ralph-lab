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

# === HumanEval/60 ===


METADATA = {}


def check_humaneval_60(candidate):
    assert candidate(1) == 1
    assert candidate(6) == 21
    assert candidate(11) == 66
    assert candidate(30) == 465
    assert candidate(100) == 5050

def test_sum_to_n_humaneval():
    check_humaneval_60(sum_to_n)

# === HumanEval/61 ===


METADATA = {}


def check_humaneval_61(candidate):
    assert candidate("()")
    assert candidate("(()())")
    assert candidate("()()(()())()")
    assert candidate("()()((()()())())(()()(()))")
    assert not candidate("((()())))")
    assert not candidate(")(()")
    assert not candidate("(")
    assert not candidate("((((")
    assert not candidate(")")
    assert not candidate("(()")
    assert not candidate("()()(()())())(()")
    assert not candidate("()()(()())()))()")

def test_correct_bracketing_humaneval():
    check_humaneval_61(correct_bracketing)

# === HumanEval/62 ===


METADATA = {}


def check_humaneval_62(candidate):
    assert candidate([3, 1, 2, 4, 5]) == [1, 4, 12, 20]
    assert candidate([1, 2, 3]) == [2, 6]
    assert candidate([3, 2, 1]) == [2, 2]
    assert candidate([3, 2, 1, 0, 4]) == [2, 2, 0, 16]
    assert candidate([1]) == []

def test_derivative_humaneval():
    check_humaneval_62(derivative)

# === HumanEval/63 ===


METADATA = {}


def check_humaneval_63(candidate):
    assert candidate(2) == 1
    assert candidate(1) == 0
    assert candidate(5) == 4
    assert candidate(8) == 24
    assert candidate(10) == 81
    assert candidate(12) == 274
    assert candidate(14) == 927

def test_fibfib_humaneval():
    check_humaneval_63(fibfib)

# === HumanEval/64 ===
def check_humaneval_64(candidate):

    # Check some simple cases
    assert candidate("abcde") == 2, "Test 1"
    assert candidate("Alone") == 3, "Test 2"
    assert candidate("key") == 2, "Test 3"
    assert candidate("bye") == 1, "Test 4"
    assert candidate("keY") == 2, "Test 5"
    assert candidate("bYe") == 1, "Test 6"
    assert candidate("ACEDY") == 3, "Test 7"

    # Check some edge cases that are easy to work out by hand.
    assert True, "This prints if this assert fails 2 (also good for debugging!)"

def test_vowels_count_humaneval():
    check_humaneval_64(vowels_count)
