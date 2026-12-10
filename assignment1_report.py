# assignment1_report.py
# Assignment 1 (electronic structure): checks that your work is complete and makes the
# printable report, assignment1_report.pdf, to bring to the midterm.
#
# On the cluster:
#     cd ~/AdvancedStatMechAssignments
#     module load StdEnv/2023 python/3.11 scipy-stack/2023b
#     python assignment1_report.py

from report_pages import figure, results, fill_in, orca, transition_state, build

E1, E2, E3, E4, E5 = ('Ex 1: H2+', 'Ex 2: Thermochem', 'Ex 3: Carbonyls', 'Ex 4: SN2', 'Ex 5: Diels-Alder')
items = []

# ---- Exercise 1
UP = 'Make it with the Colab notebook, then upload it with your SFTP client into the h2plus folder.'
items += [
    figure(E1, 'Potential energy surface of H2+', 'h2plus/pes1.png', UP,
           write=['Label the bonding and antibonding curves and the dissociation limit.', 'Mark Re and De.']),
    figure(E1, 'Potential energy surface of He2 3+', 'h2plus/pes2.png', UP, write=['Why is there no minimum?']),
    fill_in(E1, 'Values read from your plots', ['quantity', 'your LCAO result', 'exact'],
            [['Re of H2+ (Angstrom)', '', '1.06'], ['De of H2+ (eV)', '', '2.79'], ['Does He2 3+ have a minimum?']],
            widths=[0.45, 0.3, 0.25]),
]

# ---- Exercise 2
MOLS = ['h2', 'n2', 'o2', 'co', 'co2', 'h2o', 'nh3', 'ch4', 'c2h4', 'c2h6']
NAMES = ['H₂', 'N₂', 'O₂', 'CO', 'CO₂', 'H₂O', 'NH₃', 'CH₄', 'C₂H₄', 'C₂H₆']
METHODS = ['HF', 'PBE', 'PBE0', 'MP2', 'CCSD(T)//MP2']
for folder, label, script in [('hf', 'HF', 'hf.sh'), ('pbe', 'PBE', 'pbe.sh'), ('pbe0', 'PBE0', 'pbe0.sh'), ('mp2', 'MP2', 'mp2-ccsd.sh')]:
    items.append(results(E2, '%s calculations (10 molecules)' % label,
                         [orca('qm_thermochem/%s/%s.out' % (folder, m)) for m in MOLS],
                         'cd qm_thermochem/%s  and  sbatch %s' % (folder, script)))
items.append(results(E2, 'CCSD(T) calculations (10 molecules)', [orca('qm_thermochem/mp2/%s-ccsdt.out' % m) for m in MOLS],
                     'cd qm_thermochem/mp2  and  sbatch mp2-ccsd.sh'))
items += [
    fill_in(E2, 'Enthalpy of each molecule at 298 K (hartree)', ['molecule'] + METHODS, [[n] for n in NAMES],
            note='CCSD(T)//MP2:  H = E(CCSD(T)) + [ H(MP2) - E(MP2) ]', widths=[0.15] + [0.17] * 5),
    fill_in(E2, 'Enthalpies of reaction (kJ/mol)', ['method', '(1)', '(2)', '(3)', '(4)', '(5)'],
            [[m] for m in METHODS + ['Experiment']],
            note='(1) N₂ + 3 H₂ → 2 NH₃\n(2) CH₄ + 2 O₂ → CO₂ + 2 H₂O\n(3) O₂ + 2 H₂ → 2 H₂O\n'
                 '(4) CO + H₂O → CO₂ + H₂\n(5) C₂H₄ + H₂ → C₂H₆\n1 hartree = 2625.5 kJ/mol.  Source of the experimental values:'),
]

# ---- Exercise 3
CARBONYLS = ['co', 'ti-co6', 'v-co6', 'cr-co6', 'mn-co6', 'fe-co6', 'ru-co6', 'os-co6']
items += [
    results(E3, 'Calculations of CO and the seven hexacarbonyls',
            [orca('metal_carbonyls/%s.out' % c) for c in CARBONYLS], 'cd metal_carbonyls  and  sbatch metal_carbonyls.sh'),
    fill_in(E3, 'Metal carbonyls', ['species', 'exptl C-O stretch (cm⁻¹)', 'DFT C-O stretch (cm⁻¹)', 'C-O bond order', 'HOMO energy (eV)'],
            [['CO', '2142'], ['[Ti(CO)₆]²⁻', '1750'], ['[V(CO)₆]⁻', '1847'], ['Cr(CO)₆', '1986'], ['[Mn(CO)₆]⁺', '2100'],
             ['[Fe(CO)₆]²⁺', '2204'], ['[Ru(CO)₆]²⁺', '2199'], ['[Os(CO)₆]²⁺', '2190']],
            note='Underline the species with the weakest C-O bond and the one with the strongest.', widths=[0.2, 0.22, 0.22, 0.18, 0.18]),
]

# ---- Exercise 4
items += [
    results(E4, 'Reactant, product and scan calculations',
            [orca('qm_sn2/%s.out' % n) for n in ('reactants', 'products', 'scan')],
            'cd qm_sn2  and  sbatch reactants.sh, products.sh, scan.sh'),
    results(E4, 'Transition state (one imaginary frequency)', [transition_state('qm_sn2/tsopt.out')],
            'Copy the highest scan point to tsinitial.xyz, then sbatch tsopt.sh'),
    figure(E4, 'SN2 relaxed scan', 'qm_sn2/scan.png', 'cd qm_sn2  and  python plot_scan.py',
           data=['qm_sn2/scan.relaxscanact.dat'], write=['Label the reactant complex, the approximate transition state and the products.']),
    figure(E4, 'SN2 transition state', 'qm_sn2/ts.png', 'Take the picture in VMD and upload it as ts.png into the qm_sn2 folder.',
           write=['The C-F and C-Cl distances.', 'One sentence describing the motion of the imaginary mode.']),
    fill_in(E4, 'SN2 energies and rate constant', ['quantity', 'value'],
            [['G(reactants) (Eh)'], ['G(transition state) (Eh)'], ['G(products) (Eh)'], ['imaginary frequency (cm⁻¹)'],
             ['ΔG of reaction (kJ/mol)'], ['ΔG of activation (kJ/mol)'], ['rate constant k at 298 K (s⁻¹)']],
            note='Eyring equation:  k = (kB T / h) exp(-ΔG‡ / RT)', widths=[0.55, 0.45]),
]

# ---- Exercise 5
items += [
    results(E5, 'Reactant, product and scan calculations',
            [orca('qm_diels_alder/%s.out' % n) for n in ('butadiene', 'ethene', 'cyclohexene', 'scan')],
            'cd qm_diels_alder  and  sbatch reactants.sh, products.sh, scan.sh'),
    results(E5, 'Transition state (one imaginary frequency)', [transition_state('qm_diels_alder/tsopt.out')],
            'Copy the highest scan point to tsinitial.xyz, then sbatch tsopt.sh'),
    figure(E5, 'Diels-Alder relaxed scan', 'qm_diels_alder/scan.png', 'cd qm_diels_alder  and  python plot_scan.py',
           data=['qm_diels_alder/scan.relaxscanact.dat'], write=['Label the reactants, the approximate transition state and the products.']),
    figure(E5, 'Diels-Alder transition state', 'qm_diels_alder/ts.png',
           'Take the picture in VMD and upload it as ts.png into the qm_diels_alder folder.',
           write=['The two forming C-C distances.', 'One sentence describing the motion of the imaginary mode.']),
    fill_in(E5, 'Diels-Alder energies (hartree)', ['energy', 'butadiene', 'ethene', 'transition state', 'cyclohexene'],
            [['E'], ['ZPE'], ['E + ZPE'], ['H'], ['G']], widths=[0.16, 0.21, 0.21, 0.21, 0.21]),
    fill_in(E5, 'Diels-Alder barrier and reaction energy (kJ/mol)', ['energy', 'barrier', 'reaction energy'],
            [['E'], ['E + ZPE'], ['H (298 K)'], ['G (298 K)']], note='Imaginary frequency of the transition state (cm⁻¹):'),
]

build(1, 'Electronic structure calculations', items)
