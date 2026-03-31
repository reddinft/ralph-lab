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

# === HumanEval/5 ===


METADATA = {
    'author': 'jt',
    'dataset': 'test'
}


def check_humaneval_5(candidate):
    assert candidate([], 7) == []
    assert candidate([5, 6, 3, 2], 8) == [5, 8, 6, 8, 3, 8, 2]
    assert candidate([2, 2, 2], 2) == [2, 2, 2, 2, 2]

def test_intersperse_humaneval():
    check_humaneval_5(intersperse)

# === HumanEval/6 ===


METADATA = {
    'author': 'jt',
    'dataset': 'test'
}


def check_humaneval_6(candidate):
    assert candidate('(()()) ((())) () ((())()())') == [2, 3, 1, 3]
    assert candidate('() (()) ((())) (((())))') == [1, 2, 3, 4]
    assert candidate('(()(())((())))') == [4]

def test_parse_nested_parens_humaneval():
    check_humaneval_6(parse_nested_parens)

# === HumanEval/7 ===


METADATA = {
    'author': 'jt',
    'dataset': 'test'
}


def check_humaneval_7(candidate):
    assert candidate([], 'john') == []
    assert candidate(['xxx', 'asd', 'xxy', 'john doe', 'xxxAAA', 'xxx'], 'xxx') == ['xxx', 'xxxAAA', 'xxx']
    assert candidate(['xxx', 'asd', 'aaaxxy', 'john doe', 'xxxAAA', 'xxx'], 'xx') == ['xxx', 'aaaxxy', 'xxxAAA', 'xxx']
    assert candidate(['grunt', 'trumpet', 'prune', 'gruesome'], 'run') == ['grunt', 'prune']

def test_filter_by_substring_humaneval():
    check_humaneval_7(filter_by_substring)

# === HumanEval/8 ===


METADATA = {
    'author': 'jt',
    'dataset': 'test'
}


def check_humaneval_8(candidate):
    assert candidate([]) == (0, 1)
    assert candidate([1, 1, 1]) == (3, 1)
    assert candidate([100, 0]) == (100, 0)
    assert candidate([3, 5, 7]) == (3 + 5 + 7, 3 * 5 * 7)
    assert candidate([10]) == (10, 10)

def test_sum_product_humaneval():
    check_humaneval_8(sum_product)

# === HumanEval/9 ===


METADATA = {
    'author': 'jt',
    'dataset': 'test'
}


def check_humaneval_9(candidate):
    assert candidate([]) == []
    assert candidate([1, 2, 3, 4]) == [1, 2, 3, 4]
    assert candidate([4, 3, 2, 1]) == [4, 4, 4, 4]
    assert candidate([3, 2, 3, 100, 3]) == [3, 3, 3, 100, 100]

def test_rolling_max_humaneval():
    check_humaneval_9(rolling_max)
