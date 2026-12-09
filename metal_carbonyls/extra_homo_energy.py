#!/usr/bin/env python
# extra_homo_energy.py
# Reads ORCA output files and prints the energy (Hartree) of the highest
# occupied molecular orbital (HOMO) of each metal carbonyl.
#
# Usage:  python extra_homo_energy.py   (the list of output files is at the bottom)

import numpy as np
import matplotlib.pyplot as plt
import sys

def parse_orca_output(filepath):
    """Parse ORCA output file to extract MO energies."""
    mo_energies = []
    with open(filepath, 'r') as file:
        in_mo_section = False
        lines=file.readlines()
        c=0                            # c is our current line number
        while c<len(lines):
            # find the heading of the orbital energy table
            if("ORBITAL ENERGIES" in lines[c]):
                break
            c+=1
        c+=4                           # the table starts 4 lines below its heading
        while c<len(lines):
            # Stop parsing when we reach the end of the MO energies section
            # Extract MO energies
            columns = lines[c].split()
            if len(columns) != 4:
                break

            occupancy=int(float(columns[1]))   # 2 = filled, 0 = empty
            if(occupancy<2):           # first empty orbital reached: stop
                break
            energy = float(columns[2])  # orbital energy in Hartree (3rd column)
                                        # the last value kept before stopping is the HOMO
            c=c+1
    
    return (energy)


# These names are the files written by metal_carbonyls.sh
# Loop over the output files and print the HOMO energy of each
for name in ['ti-co6.out', 'v-co6.out', 'cr-co6.out', 'mn-co6.out', 'fe-co6.out', 'ru-co6.out', 'os-co6.out']:
    homo_energy = parse_orca_output(name)
    print(name + ' ' + str(homo_energy))
