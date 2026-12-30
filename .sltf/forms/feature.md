# SLTF request: feature

id: (the request maker sets this)
kind: feature
title: (1 line)
repo: (path of the git repository)
base: main
requester: (stephen | slf | agent:NAME)
channel: (chat | slf | request-maker | schedule | brief)
author: (who wrote this text: stephen | slf | agent:NAME)
confirmed: none
importance: (low | medium | high)
undo: (easy | medium | hard)
paths: (optional: the files or folders that you expect to change, with commas)
lanes: (optional, path L only: lanes to add to code and security: ui, ux)
test: (optional: the command that runs the full test suite)

## Goal

(1 sentence: what the user can do after this feature.)

## Requirements

- R1: (1 line each. Say what, not how.)
- R2:

## Limits

(Optional. What the feature must not do or change.)

## Test information

(Optional: data, commands, or cases that help the tester. The suite of record comes from the field `test` or from the policy, not from a node.)

## Scope changes

(Empty at the entrance. SLTF writes each change to your request here.)
