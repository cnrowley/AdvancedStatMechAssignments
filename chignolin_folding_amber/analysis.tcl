# analysis.tcl  (run with VMD:  vmd -dispdev text -e analysis.tcl)
# Analyses the chignolin trajectory frame by frame and writes folding.dat:
# time, radius of gyration, number of hydrogen bonds, surface area (SASA), and secondary structure.

# Percentage of residues in beta structure (E = extended strand, B = bridge).
# 'structure' is the list of one-letter codes for each residue.
proc percentsheet {structure} {
    set total 0
    set scount 0
    foreach s $structure {
        if { ($s == "E" || $s == "B") } {incr scount}
        incr total
    }
    return [ expr {100.0 * $scount / $total} ]
}


# Percentage of residues in helix (H, G, I = alpha, 3-10 and pi helix); not used below
proc percenth {structure} {
    set total 0
    set hcount 0
    foreach s $structure {
	if { ($s == "H" || $s == "G" || $s == "I") } { incr hcount }
	incr total
    }
    return [ expr { 100.0 * $hcount / $total} ]
}


# load the structure and the trajectory
mol new pout type parm7 waitfor all
mol addfile {traj1.dcd} waitfor all 

# the results go to folding.dat
set fd [open "folding.dat" "w"]
puts $fd "#time,r_gyr,n_hb,sasa,sheet"
# select the protein atoms and count frames
set selprot [atomselect	top "protein"]
set nf [molinfo top get numframes] 

# For every frame: radius of gyration, hydrogen bonds, surface area, secondary structure
for {set i 0} {$i < $nf} {incr i} { 
animate goto $i
mol reanalyze top
mol ssrecalc 0
set rg [measure rgyr $selprot]
set hb [measure hbonds 3.0 30.0 $selprot]
set nhb [llength [lindex $hb 0]]
set sa [measure sasa 1.4 $selprot]

set ss [$selprot get structure]
set ps [percentsheet $ss]
# time in ns = frame number x (steps between frames) x (time step) -- change if your settings differ
set time [ expr {$i * 4.0 * 25000 / 1000000 } ]
puts $fd "$time,$rg,$nhb,$sa,$ps"
}

close $fd

quit

