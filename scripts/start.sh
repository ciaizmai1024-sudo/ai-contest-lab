#!/usr/bin/env bash
source "$(dirname "$0")/lib.sh"; load_env; dc up -d postgres portal jupyterhub nginx
