# SLTF request: bug fix

id: (the request maker sets this)
kind: bug
title: (1 line)
repo: (path of the git repository)
base: main
requester: (stephen | slf | agent:NAME)
channel: (chat | slf | request-maker | schedule | brief)
author: (who wrote this text: stephen | slf | agent:NAME)
confirmed: none
importance: (low | medium | high)
undo: (easy | medium | hard)
paths: (optional: the files that you expect to change, with commas)
lanes: (optional, path L only: lanes to add to code and security: ui, ux)
test: (optional: the command that runs the full test suite)

## Goal

(1 sentence: what must be true after the fix.)

## Current behavior

(What the software does now. Give the command and the output if you can.)

## Expected behavior

(What the software must do.)

## Unchanged behavior

(What must stay the same. This becomes a regression test.)

## Requirements

- R1: (optional: more requirements, 1 line each)

## Test information

(Optional: data, commands, or cases that help the tester. The suite of record comes from the field `test` or from the policy, not from a node.)

## Scope changes

(Empty at the entrance. SLTF writes each change to your request here.)
