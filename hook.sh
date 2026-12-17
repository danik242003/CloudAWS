#!/bin/bash
S=$(aws configure get aws_secret_access_key)
if git diff --cached | grep -qE "AKIA[A-Z0-9]{16}" ||
   git diff --cached | grep -qF "$S"; then
  echo "BLOCKED: AWS key found"
  exit 1
fi
