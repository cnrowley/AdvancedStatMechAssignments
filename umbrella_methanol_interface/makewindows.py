# makewindows.py
# Sets up the umbrella-sampling calculation: creates window_0 ... window_34,
# copies the starting structure and NAMD input files into each, writes the
# harmonic restraint (umbrella.tcl) that holds methanol at a different height z,
# and submits each window to the queue.
#
# Usage:  python makewindows.py      (run once, on the cluster login node)

import os, shutil
import sys
import subprocess

# Submit one window to the cluster queue (sbatch) by writing a job script on the fly
def sub(cwd, w):
    # the fixed part of the job script (resources and modules)
    pbslines="""#!/bin/bash
#SBATCH --account=rrg-crowley-ac
#SBATCH --output std.out
#SBATCH --mem-per-cpu=1024M 
#SBATCH --ntasks=8
#SBATCH --nodes=1
#SBATCH --time=12:00:00

module purge
module load   StdEnv/2020  intel/2020.1.217 namd-multicore/2.14

"""
    p=subprocess.Popen(['sbatch'], stdin=subprocess.PIPE, stdout=subprocess.PIPE)

    # send the job script text to sbatch, then add the lines that depend on the window
    for l in pbslines:
        p.stdin.write(l.encode())
    p.stdin.write(('#SBATCH -N ' + w + '\n\n').encode())
    p.stdin.write(('cd ' + cwd + '/' + w + '\n').encode())
    
    # run equilibration first, then production
    p.stdin.write('namd2 +p8 tip4p-methanol-umb-eq.conf >& tip4p-methanol-umb-eq.out\n'.encode())
    p.stdin.write('namd2 +p8 tip4p-methanol-umb-prod.conf >& tip4p-methanol-umb-prod.out\n'.encode())
    p.stdin.close()
    p.wait()
    jobid=p.stdout.read()[:-1]        # sbatch replies with the job number
    p.stdout.close()
    print(jobid)


# The restraint file written into every window. It has two parts:
#  1) 'slabcom' keeps the centre of the slab (the interface) fixed at z = 0
#  2) 'solute1' is the z distance of methanol from the slab, held near a chosen
#     centre by a harmonic spring (force constant in kcal/mol/A^2).
# Only the centre (added further down) differs from window to window.
tclLines="""
colvarsTrajFrequency 100

colvar {
  name slabcom
  distanceZ {
     main {
        atomsFile ../slab.pdb
        atomsCol  B
        atomsColValue 1.0
     }

     ref {
       dummyAtom ( 0.000, 0.000, 0.000 )
     }
     axis (0.0, 0.0, 1.0)
  }
}
  
colvar {
  name solute1
  distanceZ {
     main {
       atomsFile ../solv.pdb
       atomsCol  B
       atomsColValue 1.0
     }
  
     ref {
       atomsFile ../slab.pdb
       atomsCol  B
       atomsColValue 1.0
     }
  
     axis (0.0, 0.0, 1.0)
   }
}

harmonic {
  name slabrestcom
  colvars  slabcom
  centers 0.0
  forceConstant 1
}

harmonic {
  name soluterest1
  colvars  solute1
  forceConstant 5.0  
"""

cwd=os.getcwd()                    # remember the current directory

# Make one directory per window and start its simulations.
# Window i holds methanol at z = 34 - i, so the windows step from 34 A down to 0 A.

for i in range(0, 35):
    print('Window ' + str(i))
    print('Making subdirectory ' + 'window_' + str(i))
    os.mkdir('window_' + str(i))
    print('Copying window_' + str(i) + '.pdb to window_' + str(i) + '/initial.pdb')
    shutil.copyfile('window_' + str(i) + '.pdb', 'window_' + str(i) + '/initial.pdb')
    print('Copying tip4p-methanol-umb-eq.conf to window_' + str(i) + '/tip4p-methanol-umb-eq.conf')
    shutil.copyfile('tip4p-methanol-umb-eq.conf', 'window_' + str(i) + '/tip4p-methanol-umb-eq.conf')
    print('Copying tip4p-methanol-umb-prod.conf to window_' + str(i) + '/tip4p-methanol-umb-prod.conf')
    shutil.copyfile('tip4p-methanol-umb-prod.conf', 'window_' + str(i) + '/tip4p-methanol-umb-prod.conf')
    
    # write the restraint file for this window
    tclOutput=open('window_' + str(i) + '/umbrella.tcl', 'w')
    
    print('Writing TCL restraint for window ' + str(i))
    for l in tclLines:
        tclOutput.write(l)
    tclOutput.write('   centers ' + str(float(34-i)) + '\n')
    tclOutput.write('}\n')
    tclOutput.close()
    
    sub(cwd, 'window_' + str(i))     # submit the job for this window
    print("")
