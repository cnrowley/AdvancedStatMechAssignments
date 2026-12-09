# gofr.tcl  (run with VMD:  vmd -dispdev text -e gofr.tcl)
# Computes the radial distribution function g(r) of the water oxygens from the trajectory
# and writes it to gofr.dat. Columns: r (Angstrom), g(r), running coordination number, running count.

# the structure file (psf: which atom is which) and the trajectory (dcd: positions in time)
set psf tip4p-fb.psf
set dcd tip4p-fb.dcd

# load both into VMD
mol load psf $psf dcd $dcd
set outfile1 [open gofr.dat w]

# two atom selections: oxygen atoms ('OH2') against oxygen atoms
set sel1 [atomselect top "name OH2"]
set sel2 [atomselect top "name OH2"]
# bin width 0.05 A out to 12 A, using periodic boundaries, over all frames (first 0, last -1 = end)
set gr0 [measure gofr $sel1 $sel2 delta 0.05 rmax 12.0 usepbc 1 selupdate 1 first 0 last -1 step 1]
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

