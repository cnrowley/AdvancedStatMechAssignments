#!/bin/bash
# install.sh: run ONCE on the login node, with   bash install.sh
# Sets up the shared Python environment (~/simenv) used by the analysis jobs.
# All the work is done by install_python_env.sh in the top folder.
bash "$(dirname "$0")/../install_python_env.sh"
