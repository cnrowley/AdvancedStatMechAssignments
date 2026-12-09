# colvar_com.tcl: a Colvars restraint that keeps the centre of mass of the peptide at the origin,
# so the unfolded peptide does not drift. Colvars is the NAMD collective variables module: it measures a quantity of interest (here a distance or angle) every few steps and can write it to a file.

# the quantity to measure: distance between two groups
colvar {
    name protcom
    distance {
        group1 {
           atomsFile unfold-rest.pdb
           atomsCol  O
           atomsColValue 1.0
        }

        # group 2 is just the origin point (0,0,0)
        group2 {
            dummyAtom ( 0.000, 0.000, 0.000 )
        }
    }
}

# a spring (harmonic restraint) on that distance: it pulls the distance toward centers
# with strength forceConstant (kcal/mol/A^2)
harmonic {
  name restcom
  colvars  protcom
  centers 0.0
  forceConstant 1.0
}


