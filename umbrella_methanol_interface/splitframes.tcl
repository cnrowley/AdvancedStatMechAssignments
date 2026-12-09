# splitframes.tcl  (run with VMD:  vmd -dispdev text -e splitframes.tcl)
# Cuts the targeted-MD trajectory (methanol pulled from z = 35 A to 0 A) into single frames,
# window_0.pdb ... window_34.pdb. Each one is the starting structure of one umbrella window.

# load the structure and the whole trajectory
mol new methanol-interface.psf
mol addfile methanol-interface-35-0.dcd waitfor all
# how many frames the trajectory has
set nframes [molinfo top get numframes] 
set sel [atomselect top all]
put $nframes
# visit each frame in turn and save the whole system as a PDB file
for {set i 0} {$i < $nframes} {incr i }  { 
animate goto $i 
display update
$sel writepdb window_$i.pdb 
} 

quit
