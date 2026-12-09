# summary.py
# Prints the barrier and the reaction energy for every method in single_points.json,
# and the enthalpy and free energy changes from the frequency calculations (thermo.json).
# Energies are in kJ/mol. Run it when steps 1 to 5 are finished:   python summary.py

import json

HARTREE_TO_KJ = 2625.4996

sp = json.load(open('single_points.json'))
print('Electronic energies (no zero-point or thermal corrections)')
print(f'{"method/basis":22s} {"barrier":>10s} {"reaction":>10s}   (kJ/mol)')
for method, e in sp.items():
    barrier = (e['TS'] - e['butadiene'] - e['ethene']) * HARTREE_TO_KJ
    reaction = (e['cyclohexene'] - e['butadiene'] - e['ethene']) * HARTREE_TO_KJ
    print(f'{method:22s} {barrier:10.1f} {reaction:10.1f}')

th = json.load(open('thermo.json'))
print('\nPBE0-D3(BJ)/def2-SVP, 298.15 K and 1 atm (kJ/mol)')
print(f'{"":22s} {"barrier":>10s} {"reaction":>10s}')
for label, key in (('electronic energy E', 'E'), ('E + zero-point (ZPE)', None), ('enthalpy H', 'H'), ('free energy G', 'G')):
    def value(name):
        return th[name]['E'] + th[name]['ZPE'] if key is None else th[name][key]
    barrier = (value('TS') - value('butadiene') - value('ethene')) * HARTREE_TO_KJ
    reaction = (value('cyclohexene') - value('butadiene') - value('ethene')) * HARTREE_TO_KJ
    print(f'{label:22s} {barrier:10.1f} {reaction:10.1f}')
print('\nimaginary frequency of the TS (cm-1):', round(th['TS']['freq'][0], 1))
