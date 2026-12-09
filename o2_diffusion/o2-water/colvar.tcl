# colvar.tcl: records the x, y and z position of the O2 molecule (atoms 1 and 2).
# Colvars is the NAMD collective variables module: it measures a quantity of interest (here a distance or angle) every few steps and can write it to a file.
# The positions are written to the .colvars.traj file every 50 steps. They are later used for the
# mean-squared displacement and the diffusion coefficient.

colvarsTrajFrequency 50

# x position of O2 (distance from the origin along the x axis)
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

# y position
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


# z position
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
