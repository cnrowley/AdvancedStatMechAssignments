# assignment2_report.py
# Assignment 2 (intermolecular forces): checks that your work is complete and makes the
# printable report, assignment2_report.pdf, to bring to the midterm.
#
# First upload your three Colab plots into the assignment2 folder with your SFTP client:
#     ar_fit.png   ne_fit.png   ne_ar.png
# Then on the cluster:
#     cd ~/AdvancedStatMechAssignments
#     module load StdEnv/2023 python/3.11 scipy-stack/2023b
#     python assignment2_report.py

from report_pages import figure, fill_in, workspace, build

E1, E2, E3, E4 = ('Ex 1: Coulomb', 'Ex 2: Quadrupole', 'Ex 3: Averaging', 'Ex 4: LJ fit')


def upload(name):
    return 'Save the plot from Colab as %s and upload it into the assignment2 folder.' % name


items = [
    workspace(E1, 'Coulomb interaction of two Zn²⁺ ions',
              'Two Zn²⁺ ions are 3.500 Å apart. Calculate the Coulomb interaction energy in kJ/mol.\n'
              'Show the formula, the numbers with units, and the answer.'),
    workspace(E2, 'Quadrupole-quadrupole interaction of two ethyne molecules',
              'Two ethyne molecules, T-shaped, centres 5.00 Å apart, Θ = 2.113 × 10⁻³⁹ C m².\n'
              'Calculate the interaction energy in kJ/mol. Sketch the arrangement.'),
    workspace(E3, 'Rotational averaging of the water dipole-dipole interaction',
              'Two water molecules (μ = 1.85 D), 5.00 Å apart.\n(a) Rotationally averaged energy at 300.0 K.\n'
              '(b) Energy at the best orientation.\n(c) Rotationally averaged energy at 200.0 K.\nAll in kJ/mol.'),
    figure(E4, 'Lennard-Jones fit for Ar-Ar', 'assignment2/ar_fit.png', upload('ar_fit.png'), write=['Mark the minimum.']),
    figure(E4, 'Lennard-Jones fit for Ne-Ne', 'assignment2/ne_fit.png', upload('ne_fit.png'), write=['Mark the minimum.']),
    figure(E4, 'Predicted Ne-Ar curve and CCSD(T) points', 'assignment2/ne_ar.png', upload('ne_ar.png'),
           write=['The combined sigma and epsilon.', 'How well does the curve agree with the points?']),
    fill_in(E4, 'Lennard-Jones parameters', ['pair and method', 'ε (kJ/mol)', 'σ (Å)', 'RMSD, full', 'RMSD, near min'],
            [['Ar-Ar, min + intercept'], ['Ar-Ar, RMSD fit'], ['Ne-Ne, min + intercept'], ['Ne-Ne, RMSD fit'], ['Ne-Ar, combined']],
            note='Which parameter set would you use for argon, and why?', widths=[0.32, 0.17, 0.17, 0.17, 0.17]),
]

build(2, 'Intermolecular forces', items)
