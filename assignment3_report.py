# assignment3_report.py
# Assignment 3 (Monte Carlo and molecular dynamics): checks that your work is complete and
# makes the printable report, assignment3_report.pdf, to bring to the midterm.
#
# On the cluster:
#     cd ~/AdvancedStatMechAssignments
#     module load StdEnv/2023 python/3.11 scipy-stack/2023b
#     python assignment3_report.py

from report_pages import figure, results, fill_in, finished, build

E1, E2, E3 = ('Ex 1: Monte Carlo', 'Ex 2: g(r)', 'Ex 3: Diffusion')
SHOT = 'Take the picture in VMD and upload it into the monte_carlo folder with this name.'
RUNS = range(1, 6)

items = [
    # ---- Exercise 1
    results(E1, 'Monte Carlo simulation', [finished('monte_carlo/mc.out', 'Acceptance Ratio'), finished('monte_carlo/energy.dat', '')],
            'cd monte_carlo, compile mc.cpp, then sbatch mc.sh'),
    figure(E1, 'Argon, first frame', 'monte_carlo/first_frame.png', SHOT),
    figure(E1, 'Argon, last frame', 'monte_carlo/last_frame.png', SHOT),
    figure(E1, 'Energy against Monte Carlo step', 'monte_carlo/energy_plot.png', 'python energy_plot.py',
           data=['monte_carlo/energy.dat'], write=['Mark where equilibrium is reached.']),
    figure(E1, 'g(r) of argon, all frames', 'monte_carlo/rdf_all.png', 'python rdf.py trajectory.xyz CELL_LENGTH 0 rdf_all.png',
           data=['monte_carlo/trajectory.xyz']),
    figure(E1, 'g(r) of argon, after equilibration', 'monte_carlo/rdf_equil.png',
           'python rdf.py trajectory.xyz CELL_LENGTH SKIP rdf_equil.png', data=['monte_carlo/trajectory.xyz'],
           write=['Label the first and second coordination spheres.']),
    fill_in(E1, 'Enthalpy of vaporisation of argon', ['quantity', 'value'],
            [['equilibration step'], ['acceptance ratio'], ['average energy of the box (kJ/mol)'], ['average energy per atom (kJ/mol)'],
             ['ΔHvap, calculated (kJ/mol)'], ['ΔHvap, experiment (kJ/mol)']],
            note='ΔHvap = RT - <V>', widths=[0.6, 0.4]),
    # ---- Exercise 2
    results(E2, 'Water and methane simulations',
            [finished('rdf_water_methane/tip4p/tip4p-fb.out', 'End of program'),
             finished('rdf_water_methane/methane/methane.out', 'End of program'),
             finished('rdf_water_methane/tip4p/gofr.dat', ''), finished('rdf_water_methane/methane/gofr.dat', '')],
            'Submit tip4p.sh and methane.sh, then run vmd -dispdev text -e gofr.tcl in both folders.'),
    figure(E2, 'g(r) of water and methane', 'rdf_water_methane/rdf_water_methane.png', 'cd rdf_water_methane  and  python plot.py',
           data=['rdf_water_methane/tip4p/gofr.dat', 'rdf_water_methane/methane/gofr.dat'],
           write=['Which curve is which, and the first minimum on both.', 'Is methane an associated or a simple liquid? Why?']),
    fill_in(E2, 'Structure of water and methane', ['quantity', 'water', 'methane'],
            [['first peak (Å)'], ['height of first peak'], ['first minimum (Å)'], ['coordination number'], ['molecular radius (Å)']],
            widths=[0.4, 0.3, 0.3]),
    # ---- Exercise 3
    results(E3, 'Diffusion simulations (five runs in each solvent)',
            [finished('o2_diffusion/o2-%s/prod_%d.unwrap.colvars.traj' % (s, i), '') for s in ('water', 'pentane') for i in RUNS],
            'Submit o2-water_short.sh and o2-pentane_short.sh.'),
    results(E3, 'Mean-squared displacements',
            [finished('o2_diffusion/o2-water/water.txt', ''), finished('o2_diffusion/o2-pentane/pentane.txt', '')],
            'Run traj2diffusion on each trajectory, then average the runs into water.txt and pentane.txt.'),
    figure(E3, 'Paths of O₂ in water', 'o2_diffusion/o2-water/o2-water_traj.png', 'cd o2_diffusion/o2-water  and  python plot-traj.py',
           data=['o2_diffusion/o2-water/prod_%d.colvars.traj' % i for i in RUNS]),
    figure(E3, 'Paths of O₂ in pentane', 'o2_diffusion/o2-pentane/o2-pentane_traj.png', 'cd o2_diffusion/o2-pentane  and  python plot-traj.py',
           data=['o2_diffusion/o2-pentane/prod_%d.colvars.traj' % i for i in RUNS]),
    figure(E3, 'Mean-squared displacement against time', 'o2_diffusion/msd.png', 'cd o2_diffusion  and  python msd_plot.py',
           data=['o2_diffusion/o2-water/water.txt', 'o2_diffusion/o2-pentane/pentane.txt']),
    fill_in(E3, 'MSD at 10 ps (Å²)', ['solvent', 'run 1', 'run 2', 'run 3', 'run 4', 'run 5', 'average'], [['water'], ['pentane']],
            widths=[0.16] + [0.14] * 6),
    fill_in(E3, 'Diffusion coefficients (10⁻⁹ m²/s)', ['solvent', 'simulation', 'experiment'], [['water'], ['pentane']],
            note='MSD = 6 D t.   Source of the experimental values:'),
]

build(3, 'Monte Carlo and molecular dynamics', items)
