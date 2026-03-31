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

# === HumanEval/10 ===


METADATA = {
    'author': 'jt',
    'dataset': 'test'
}


def check_humaneval_10(candidate):
    assert candidate('') == ''
    assert candidate('x') == 'x'
    assert candidate('xyz') == 'xyzyx'
    assert candidate('xyx') == 'xyx'
    assert candidate('jerry') == 'jerryrrej'

def test_make_palindrome_humaneval():
    check_humaneval_10(make_palindrome)

# === HumanEval/11 ===


METADATA = {
    'author': 'jt',
    'dataset': 'test'
}


def check_humaneval_11(candidate):
    assert candidate('111000', '101010') == '010010'
    assert candidate('1', '1') == '0'
    assert candidate('0101', '0000') == '0101'

def test_string_xor_humaneval():
    check_humaneval_11(string_xor)

# === HumanEval/12 ===


METADATA = {
    'author': 'jt',
    'dataset': 'test'
}


def check_humaneval_12(candidate):
    assert candidate([]) == None
    assert candidate(['x', 'y', 'z']) == 'x'
    assert candidate(['x', 'yyy', 'zzzz', 'www', 'kkkk', 'abc']) == 'zzzz'

def test_longest_humaneval():
    check_humaneval_12(longest)

# === HumanEval/13 ===


METADATA = {
    'author': 'jt',
    'dataset': 'test'
}


def check_humaneval_13(candidate):
    assert candidate(3, 7) == 1
    assert candidate(10, 15) == 5
    assert candidate(49, 14) == 7
    assert candidate(144, 60) == 12

def test_greatest_common_divisor_humaneval():
    check_humaneval_13(greatest_common_divisor)

# === HumanEval/14 ===


METADATA = {
    'author': 'jt',
    'dataset': 'test'
}


def check_humaneval_14(candidate):
    assert candidate('') == []
    assert candidate('asdfgh') == ['a', 'as', 'asd', 'asdf', 'asdfg', 'asdfgh']
    assert candidate('WWW') == ['W', 'WW', 'WWW']

def test_all_prefixes_humaneval():
    check_humaneval_14(all_prefixes)
