#!/bin/bash
# Run once from Terminal:  bash ~/Desktop/ma_thesis/setup_git.sh
cd ~/Desktop/ma_thesis
git init
git add .
echo
echo "==== Files that will be committed (check: NO data files below) ===="
git status --short
echo "==================================================================="
git commit -m "Project setup: folder structure, gitignore, README, setup notebook"
echo
echo "Done. Now create a PRIVATE empty repository on github.com and run the"
echo "three 'push an existing repository' commands GitHub shows you."
