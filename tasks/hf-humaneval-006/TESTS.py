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

# === HumanEval/25 ===


METADATA = {
    'author': 'jt',
    'dataset': 'test'
}


def check_humaneval_25(candidate):
    assert candidate(2) == [2]
    assert candidate(4) == [2, 2]
    assert candidate(8) == [2, 2, 2]
    assert candidate(3 * 19) == [3, 19]
    assert candidate(3 * 19 * 3 * 19) == [3, 3, 19, 19]
    assert candidate(3 * 19 * 3 * 19 * 3 * 19) == [3, 3, 3, 19, 19, 19]
    assert candidate(3 * 19 * 19 * 19) == [3, 19, 19, 19]
    assert candidate(3 * 2 * 3) == [2, 3, 3]

def test_factorize_humaneval():
    check_humaneval_25(factorize)

# === HumanEval/26 ===


METADATA = {
    'author': 'jt',
    'dataset': 'test'
}


def check_humaneval_26(candidate):
    assert candidate([]) == []
    assert candidate([1, 2, 3, 4]) == [1, 2, 3, 4]
    assert candidate([1, 2, 3, 2, 4, 3, 5]) == [1, 4, 5]

def test_remove_duplicates_humaneval():
    check_humaneval_26(remove_duplicates)

# === HumanEval/27 ===


METADATA = {
    'author': 'jt',
    'dataset': 'test'
}


def check_humaneval_27(candidate):
    assert candidate('') == ''
    assert candidate('Hello!') == 'hELLO!'
    assert candidate('These violent delights have violent ends') == 'tHESE VIOLENT DELIGHTS HAVE VIOLENT ENDS'

def test_flip_case_humaneval():
    check_humaneval_27(flip_case)

# === HumanEval/28 ===


METADATA = {
    'author': 'jt',
    'dataset': 'test'
}


def check_humaneval_28(candidate):
    assert candidate([]) == ''
    assert candidate(['x', 'y', 'z']) == 'xyz'
    assert candidate(['x', 'y', 'z', 'w', 'k']) == 'xyzwk'

def test_concatenate_humaneval():
    check_humaneval_28(concatenate)

# === HumanEval/29 ===


METADATA = {
    'author': 'jt',
    'dataset': 'test'
}


def check_humaneval_29(candidate):
    assert candidate([], 'john') == []
    assert candidate(['xxx', 'asd', 'xxy', 'john doe', 'xxxAAA', 'xxx'], 'xxx') == ['xxx', 'xxxAAA', 'xxx']

def test_filter_by_prefix_humaneval():
    check_humaneval_29(filter_by_prefix)
