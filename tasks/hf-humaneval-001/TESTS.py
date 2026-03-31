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

# === HumanEval/0 ===


METADATA = {
    'author': 'jt',
    'dataset': 'test'
}


def check_humaneval_0(candidate):
    assert candidate([1.0, 2.0, 3.9, 4.0, 5.0, 2.2], 0.3) == True
    assert candidate([1.0, 2.0, 3.9, 4.0, 5.0, 2.2], 0.05) == False
    assert candidate([1.0, 2.0, 5.9, 4.0, 5.0], 0.95) == True
    assert candidate([1.0, 2.0, 5.9, 4.0, 5.0], 0.8) == False
    assert candidate([1.0, 2.0, 3.0, 4.0, 5.0, 2.0], 0.1) == True
    assert candidate([1.1, 2.2, 3.1, 4.1, 5.1], 1.0) == True
    assert candidate([1.1, 2.2, 3.1, 4.1, 5.1], 0.5) == False

def test_has_close_elements_humaneval():
    check_humaneval_0(has_close_elements)

# === HumanEval/1 ===


METADATA = {
    'author': 'jt',
    'dataset': 'test'
}


def check_humaneval_1(candidate):
    assert candidate('(()()) ((())) () ((())()())') == [
        '(()())', '((()))', '()', '((())()())'
    ]
    assert candidate('() (()) ((())) (((())))') == [
        '()', '(())', '((()))', '(((())))'
    ]
    assert candidate('(()(())((())))') == [
        '(()(())((())))'
    ]
    assert candidate('( ) (( )) (( )( ))') == ['()', '(())', '(()())']

def test_separate_paren_groups_humaneval():
    check_humaneval_1(separate_paren_groups)

# === HumanEval/2 ===


METADATA = {
    'author': 'jt',
    'dataset': 'test'
}


def check_humaneval_2(candidate):
    assert candidate(3.5) == 0.5
    assert abs(candidate(1.33) - 0.33) < 1e-6
    assert abs(candidate(123.456) - 0.456) < 1e-6

def test_truncate_number_humaneval():
    check_humaneval_2(truncate_number)

# === HumanEval/3 ===


METADATA = {
    'author': 'jt',
    'dataset': 'test'
}


def check_humaneval_3(candidate):
    assert candidate([]) == False
    assert candidate([1, 2, -3, 1, 2, -3]) == False
    assert candidate([1, 2, -4, 5, 6]) == True
    assert candidate([1, -1, 2, -2, 5, -5, 4, -4]) == False
    assert candidate([1, -1, 2, -2, 5, -5, 4, -5]) == True
    assert candidate([1, -2, 2, -2, 5, -5, 4, -4]) == True

def test_below_zero_humaneval():
    check_humaneval_3(below_zero)

# === HumanEval/4 ===


METADATA = {
    'author': 'jt',
    'dataset': 'test'
}


def check_humaneval_4(candidate):
    assert abs(candidate([1.0, 2.0, 3.0]) - 2.0/3.0) < 1e-6
    assert abs(candidate([1.0, 2.0, 3.0, 4.0]) - 1.0) < 1e-6
    assert abs(candidate([1.0, 2.0, 3.0, 4.0, 5.0]) - 6.0/5.0) < 1e-6

def test_mean_absolute_deviation_humaneval():
    check_humaneval_4(mean_absolute_deviation)
