# getpes.py
# Pulls a potential energy curve out of a Gaussian scan output file:
# for every scan point it writes "distance,counterpoise-corrected energy".
#
# Usage:  python getpes.py <gaussian output file> <csv file to write>

import sys, os

fh = open(sys.argv[1], 'r')            # first argument: Gaussian output file
fhout = open(sys.argv[2], 'w')         # second argument: the csv file to create

lines = fh.readlines()
en = None                              # latest energy found (None until we see one)

for i in range(0, len(lines)):
    # This line announces the counterpoise-corrected (BSSE-corrected) energy.
    # The number we want sits 4 lines further down, in column 4.
    if(lines[i][0:33] == " Counterpoise corrected energy = "):
        fields = lines[i+4].split()
        en = float(fields[3])

    # This line holds the optimised distance R(1,2) for the current scan point
    if(lines[i][0:15] == ' ! R1    R(1,2)'):
        fields = lines[i].split()
        r = float(fields[3])

        # write the pair only if an energy was already found for this point
        if(en != None):
            fhout.write(str(r) + ',' + str(en) + '\n')

fhout.close()
