#!/usr/bin/env python
# writewham.py
# Converts the NAMD colvars output of each umbrella window into a simple
# two-column file (time, z of methanol) in the folder z/, which is the input
# format the WHAM program reads.
#
# Usage:  python writewham.py        (run in the directory containing window_0 ... window_34)

import os

for i in range(0, 35):                 # loop over the 35 windows
    fname = 'window_' + str(i) + '/methanol-interface-prod.colvars.traj'

    # Skip windows whose simulation has not been run yet
    if(not os.path.exists(fname)):
        continue

    fh = open(fname, 'r')
    lines = fh.readlines()
    fh.close()

    fhout = open('z/z_' + str(i), 'w')

    for l in lines[1:]:                # skip the first (header) line
        if(l[0] != '#'):               # ignore comment lines
            f = l.split()
            if(len(f) == 3):           # a data line has 3 columns: step, interface COM, methanol z
                com = float(f[1])      # (the interface centre of mass is read but not used below)
                ch3oh_z = float(f[2])
                fhout.write(f[0] + ' ' + str(ch3oh_z) + '\n')   # write: step, methanol z
    fhout.close()
