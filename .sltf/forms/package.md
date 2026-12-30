# SLTF request: package

id: (the request maker sets this)
kind: package
title: (1 line)
repo: (path of the git repository. A new package gets a new repository.)
base: main
requester: (stephen | slf | agent:NAME)
channel: (chat | slf | request-maker | schedule | brief)
author: (who wrote this text: stephen | slf | agent:NAME)
confirmed: none
importance: (low | medium | high)
undo: (easy | medium | hard)
paths: (optional)
lanes: (optional, path L only: lanes to add to code and security: ui, ux)
test: (optional: the command that runs the full test suite)

## Goal

(1 objective sentence. SLTF builds from this sentence to a tagged release with tests, a README, and a path walk.)

## Requirements

- R1: (optional. The spec writer writes the full requirements.)

## Limits

(Optional. Language, dependencies, platform.)

## Test information

(Optional: data, commands, or cases that help the tester. The suite of record comes from the field `test` or from the policy, not from a node.)

## Scope changes

(Empty at the entrance. SLTF writes each change to your request here.)
