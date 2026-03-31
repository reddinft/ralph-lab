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

# === HumanEval/15 ===


METADATA = {
    'author': 'jt',
    'dataset': 'test'
}


def check_humaneval_15(candidate):
    assert candidate(0) == '0'
    assert candidate(3) == '0 1 2 3'
    assert candidate(10) == '0 1 2 3 4 5 6 7 8 9 10'

def test_string_sequence_humaneval():
    check_humaneval_15(string_sequence)

# === HumanEval/16 ===


METADATA = {
    'author': 'jt',
    'dataset': 'test'
}


def check_humaneval_16(candidate):
    assert candidate('') == 0
    assert candidate('abcde') == 5
    assert candidate('abcde' + 'cade' + 'CADE') == 5
    assert candidate('aaaaAAAAaaaa') == 1
    assert candidate('Jerry jERRY JeRRRY') == 5

def test_count_distinct_characters_humaneval():
    check_humaneval_16(count_distinct_characters)

# === HumanEval/17 ===


METADATA = {
    'author': 'jt',
    'dataset': 'test'
}


def check_humaneval_17(candidate):
    assert candidate('') == []
    assert candidate('o o o o') == [4, 4, 4, 4]
    assert candidate('.| .| .| .|') == [1, 1, 1, 1]
    assert candidate('o| o| .| .| o o o o') == [2, 2, 1, 1, 4, 4, 4, 4]
    assert candidate('o| .| o| .| o o| o o|') == [2, 1, 2, 1, 4, 2, 4, 2]

def test_parse_music_humaneval():
    check_humaneval_17(parse_music)

# === HumanEval/18 ===


METADATA = {
    'author': 'jt',
    'dataset': 'test'
}


def check_humaneval_18(candidate):
    assert candidate('', 'x') == 0
    assert candidate('xyxyxyx', 'x') == 4
    assert candidate('cacacacac', 'cac') == 4
    assert candidate('john doe', 'john') == 1

def test_how_many_times_humaneval():
    check_humaneval_18(how_many_times)

# === HumanEval/19 ===


METADATA = {
    'author': 'jt',
    'dataset': 'test'
}


def check_humaneval_19(candidate):
    assert candidate('') == ''
    assert candidate('three') == 'three'
    assert candidate('three five nine') == 'three five nine'
    assert candidate('five zero four seven nine eight') == 'zero four five seven eight nine'
    assert candidate('six five four three two one zero') == 'zero one two three four five six'

def test_sort_numbers_humaneval():
    check_humaneval_19(sort_numbers)
