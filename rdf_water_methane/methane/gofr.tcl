# gofr.tcl  (run with VMD:  vmd -dispdev text -e gofr.tcl)
# Computes the radial distribution function g(r) of the methane carbons from the trajectory
# and writes it to gofr.dat. Columns: r (Angstrom), g(r), running coordination number, running count.

# the structure file (psf: which atom is which) and the trajectory (dcd: positions in time)
set psf methane.psf
set dcd methane.dcd

# First frame to use. Skip the early frames, while the system is still equilibrating,
# by setting this to a larger number.
set firstframe 0

# load both into VMD
mol load psf $psf dcd $dcd
set outfile1 [open gofr.dat w]

# two atom selections: carbon atoms ('C') against carbon atoms
set sel1 [atomselect top "name C"]
set sel2 [atomselect top "name C"]
# bin width 0.05 A out to 12 A, using periodic boundaries, from firstframe to the end
set gr0 [measure gofr $sel1 $sel2 delta 0.05 rmax 12.0 usepbc 1 selupdate 1 first $firstframe last -1 step 1]
set r [lindex $gr0 0]
set gr [lindex $gr0 1]
set igr [lindex $gr0 2]
set isto [lindex $gr0 3]
# write one line per distance bin
foreach j $r k $gr l $igr m $isto {
  puts $outfile1 [format "%.4f\t%.4f\t%.4f\t%.4f" $j $k $l $m]
}
close $outfile1
exit 

