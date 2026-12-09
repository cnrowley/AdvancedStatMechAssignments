# colvar.tcl: records the backbone dihedral angles phi and psi of the dipeptide.
# Colvars is the NAMD collective variables module: it measures a quantity of interest (here a distance or angle) every few steps and can write it to a file.
# Each angle is defined by four atom numbers (their positions in the psf file); the
# values are written to the .colvars.traj file every 100 steps (colvarsTrajFrequency).

colvarsTrajFrequency 100

# phi: the dihedral angle defined by four atoms
colvar {
name phi
    dihedral {
	group1 {
	    atomnumbers 19
	}
	group2 {
	    atomnumbers 11
	}
	group3 {
	    atomnumbers 7
	}
	group4 {
	    atomnumbers 5
	}
    }
}

# psi: the next dihedral along the backbone
colvar {
name psi
    dihedral {
        group1 {
            atomnumbers 21
        }
        group2 {
            atomnumbers 19
        }
        group3 {
            atomnumbers 11
        }
        group4 {
            atomnumbers 7
        }
    }
}
