# printwham.py
# Builds the metadata file "wham.inp" that the WHAM program needs.
# For each umbrella window it records: the data file, the window centre z_0,
# and the force constant of the harmonic restraint (both are read from the
# window's umbrella.tcl, where they are the last lines of the file).
#
# Usage:  python printwham.py        (run in the directory containing window_0 ... window_34)

fhout = open('wham.inp', 'w')          # output file, opened for writing

for i in range(0, 35):                 # 35 windows, numbered 0 to 34
    fh = open('window_' + str(i) + '/umbrella.tcl', 'r')
    lines = fh.readlines()             # every line of the Tcl file, as a list

    # lines[-3] is the third line from the end: "... <force constant>"
    f = lines[-3].split()              # split the line into words
    forceConstant = float(f[1])        # second word = the force constant

    # lines[-2] is the second line from the end: "... <window centre>"
    f = lines[-2].split()
    z_0 = float(f[1])                  # second word = the restraint centre z_0 (Angstrom)

    # one line per window: <data file> <centre> <force constant>
    fhout.write('z/z_' + str(i) + ' ' + str(z_0) + ' ' + str(forceConstant) + '\n')

fhout.close()
