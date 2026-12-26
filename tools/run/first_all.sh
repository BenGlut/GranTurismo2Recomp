#!/bin/bash
# first_all.sh: generate, build and first run in one place of the queue; stops at the first step that fails.
set -e; cd "$(dirname "$0")/../.."
tools/run/generate.sh; tools/run/build.sh; tools/run/run.sh build-release tools/run/first_run.py "$@"
