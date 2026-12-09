# target-35-to-0.tcl: targeted MD. Slowly drags methanol from z = 35 A (in the vapour) to z = 0 A
# (the interface) over 3,500,000 steps. The frames are later cut out by splitframes.tcl to start the umbrella windows.
# Colvars is the NAMD collective variables module: it measures a quantity of interest (here a distance or angle) every few steps and can write it to a file.

colvarsTrajFrequency 100000

# slabcom: z position of the centre of the water slab
colvar {
  name slabcom
  distanceZ {
     main {
        atomsFile slab.pdb
        atomsCol  B
        atomsColValue 1.0
     }

     ref {
       dummyAtom ( 0.000, 0.000, 0.000 )
     }
     axis (0.0, 0.0, 1.0)
  }
}
  
# solute1: z distance of methanol from the slab
colvar {
  name solute1
  distanceZ {
     main {
       atomsFile solv.pdb
       atomsCol  B
       atomsColValue 1.0
     }
  
     ref {
       atomsFile slab.pdb
       atomsCol  B
       atomsColValue 1.0
     }
  
     axis (0.0, 0.0, 1.0)
   }
}

# hold the slab centre at z = 0 so the slab does not drift
harmonic {
  name slabrestcom
  colvars  slabcom
  centers 0.0
  forceConstant 5.0
}

# pull methanol: the spring centre moves from 35 to 0 A during targetNumSteps steps
harmonic {
   name soluterest1
   colvars  solute1
   forceConstant 5.0
   centers 35.0
   targetCenters 0.0
   targetNumSteps 3500000
}

