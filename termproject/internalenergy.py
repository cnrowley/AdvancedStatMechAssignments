#!/usr/bin/env python
# internalenergy.py
# Averages the potential energy from a NAMD log file and converts it to
# kJ/mol per molecule.
#
# Usage:  python internalenergy.py <namd log file> <number of molecules>

import re, sys

file = open(sys.argv[1], "r")          # the NAMD log file
molnum = float(sys.argv[2])            # how many molecules are in the box

fileline = file.readlines()            # all lines of the log, as a list

# Average column 14 of every "ENERGY:" line, converted from kcal to kJ
def grep(string, file):
    expr = re.compile(string)          # the text pattern to look for
    etotal = 0.0                       # running sum of the energies
    num = 0                            # how many lines matched
    for text in fileline:
        match = expr.search(text)
        if match != None:              # this line contains the pattern
            x = match.string
            y = list(x.split())
            etotal = etotal + float(y[13])   # column 14 = potential energy (kcal/mol)
            num = num + 1

    etotal = etotal * 4.186 / num      # mean, with kcal -> kJ (1 kcal = 4.186 kJ)
    return(etotal)

inte = grep("ENERGY:  ", file)         # mean energy of the whole box
inte = inte / molnum                   # per molecule

print('INTERNAL ENERGY: ' + str(inte) + ' kJ/mol\n')
