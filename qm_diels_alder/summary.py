# summary.py
# Collects the energies from the ORCA output files and prints the barrier and the reaction energy.
#
# It reads butadiene.out, ethene.out, cyclohexene.out and tsopt.out (each an optimisation followed by a
# frequency calculation) and takes from each:
#   E    the final electronic energy (FINAL SINGLE POINT ENERGY)
#   ZPE  the zero-point energy (Non-thermal (ZPE) correction)
#   H    the enthalpy at 298.15 K (Total Enthalpy)
#   G    the Gibbs energy at 298.15 K and 1 atm (Final Gibbs free energy)
# The transition state must have exactly one imaginary (negative) frequency.
#
# Usage:  python summary.py

import re

HARTREE_TO_KJ = 2625.4996


def last(text, pattern):
    """The last number that follows the pattern in the output text (None if there is none)."""
    found = re.findall(pattern + r'\s+(-?\d+\.\d+)', text)
    return float(found[-1]) if found else None


def read(name):
    text = open(name + '.out', errors='ignore').read()
    values = {'E': last(text, r'FINAL SINGLE POINT ENERGY'),
              'ZPE': last(text, r'Non-thermal \(ZPE\) correction'),
              'H': last(text, r'Total Enthalpy\s+\.\.\.'),
              'G': last(text, r'Final Gibbs free energy\s+\.\.\.')}
    block = text.rsplit('VIBRATIONAL FREQUENCIES', 1)[-1] if 'VIBRATIONAL FREQUENCIES' in text else ''
    values['imaginary'] = [float(f) for f in re.findall(r'^\s*\d+:\s+(-\d+\.\d+)\s+cm', block, re.M)]
    return values


species = {name: read(name) for name in ('butadiene', 'ethene', 'tsopt', 'cyclohexene')}
print('imaginary frequencies of the transition state (cm-1):', species['tsopt']['imaginary'])
if len(species['tsopt']['imaginary']) != 1:
    print('WARNING: a transition state has exactly ONE imaginary frequency. Check tsopt.out.')

print('\nenergy                      barrier (kJ/mol)   reaction energy (kJ/mol)')
for label, get in (('electronic E', lambda s: s['E']),
                   ('E + ZPE', lambda s: s['E'] + s['ZPE']),
                   ('enthalpy H (298 K)', lambda s: s['H']),
                   ('Gibbs energy G (298 K)', lambda s: s['G'])):
    reactants = get(species['butadiene']) + get(species['ethene'])
    barrier = (get(species['tsopt']) - reactants) * HARTREE_TO_KJ
    reaction = (get(species['cyclohexene']) - reactants) * HARTREE_TO_KJ
    print(f'{label:26s}  {barrier:12.1f}  {reaction:18.1f}')
