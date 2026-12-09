# colvar.tcl: adaptive biasing force (ABF) setup for the deprotonated rotaxane.
# Colvars is the NAMD collective variables module: it measures a quantity of interest (here a distance or angle) every few steps and can write it to a file.
# The coordinate zPos is the position of the ring (selcyc.pdb) relative to a point on the axle
# (selsta.pdb) along the x axis. ABF adds a force that cancels the average force along zPos, so
# the ring samples the whole range -10 to 10 A and the PMF can be read from the result.

colvarsTrajFrequency 1000

 colvar {
     name zPos
     distanceZ {
 	main {
           atomsFile sel.pdb
           atomsCol  O
           atomsColValue 1.0
 	}

 	ref {
           atomsFile stationsel.pdb
           atomsCol  O
           atomsColValue 1.0
	}
        axis (1.0, 0.0, 0.0) 
     }
     # range of the coordinate, with soft walls at the ends; width = bin size (A)
     lowerBoundary -10
     upperBoundary 10.0
     lowerwallconstant 10
     upperwallconstant 10.0
     width 0.1
}

# ABF: collect forces in each bin; a bin is sampled after fullSamples visits
abf {
  colvars  zPos
  fullSamples 100
  hideJacobian
}

