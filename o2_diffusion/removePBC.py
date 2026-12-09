# removePBC.py
# In a simulation with periodic boundary conditions a molecule that leaves
# the box on one side re-enters on the other, so its coordinate "jumps".
# To measure diffusion we need the continuous path, so this script adds or
# subtracts one box length whenever it sees such a jump (it "unwraps" the path).
#
# Usage:  python removePBC.py <input colvars.traj> <output file> <box length in Angstrom>

import sys

fh = open(sys.argv[1], 'r')            # input trajectory (wrapped coordinates)
fhout = open(sys.argv[2], 'w')         # output trajectory (unwrapped coordinates)
lines = fh.readlines()
dim = float(sys.argv[3])               # box edge length

offset = [0, 0, 0, 0]                  # running total of box lengths added to x, y, z
                                       # (index 0 is the time step and is never changed)
data_prev = list(map(float, lines[1].split()))   # the previous line's numbers

print(sys.argv[1])
print(sys.argv[2])

for l in lines:
    if(l[0] == '#'):                   # skip comment lines
        continue

    data = list(map(float, l.split())) # columns: step, x, y, z
    for i in range(1, 4):              # x, y and z in turn
        # A move of more than half a box in one step must be a wrap-around,
        # not real motion, so cancel it by shifting by one box length.
        if((data[i] - data_prev[i]) > dim/2):
            offset[i] = offset[i] - dim
        if((data[i] - data_prev[i]) < -dim/2):
            offset[i] = offset[i] + dim
    fhout.write(str(data[0]) + ' ' + str(data[1]+offset[1]) + ' ' + str(data[2]+offset[2]) + ' ' + str(data[3]+offset[3]) + '\n')
    data_prev = data                   # remember this line for the next comparison

fhout.close()
