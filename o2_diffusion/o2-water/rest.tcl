# rest.tcl: the same x, y and z coordinates of O2 as colvar.tcl, but with weak springs added
# that keep O2 near the origin. Used while equilibrating, so the molecule does not wander across the box.
# Colvars is the NAMD collective variables module: it measures a quantity of interest (here a distance or angle) every few steps and can write it to a file.

colvarsTrajFrequency 1000

# x, y and z position of O2 (atoms 1 and 2)
colvar {
    name soluteX
    distanceZ {
        main {
            atomnumbers { 1 2 }
        }

        ref {
            dummyAtom ( 0.000, 0.000, 0.000 )
        }

        axis (1.0, 0.0, 0.0)
    }
}

colvar {
    name soluteY
    distanceZ {
        main {
            atomnumbers { 1 2 }
        }

        ref {
            dummyAtom ( 0.000, 0.000, 0.000 )
        }

        axis (0.0, 1.0, 0.0)
    }
}


colvar {
    name soluteZ
    distanceZ {
        main {
            atomnumbers { 1 2 }
        }

        ref {
            dummyAtom ( 0.000, 0.000, 0.000 )
        }

        axis (0.0, 0.0, 1.0)
    }
}



# one spring per coordinate, centred at 0, force constant 10 kcal/mol/A^2
harmonic {
    name soluterestX
    colvars  soluteX
    centers 0.0
    forceConstant 10.0
}

harmonic {
    name soluterestY
    colvars  soluteY
    centers 0.0
    forceConstant 10.0
}

harmonic {
    name soluterestZ
    colvars  soluteZ
    centers 0.0
    forceConstant 10.0
}

