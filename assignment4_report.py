# assignment4_report.py
# Assignment 4 (machine learning): checks that your work is complete and makes the
# printable report, assignment4_report.pdf, to bring to the midterm.
#
# On the cluster:
#     cd ~/AdvancedStatMechAssignments
#     module load StdEnv/2023 python/3.11 scipy-stack/2023b
#     python assignment4_report.py

from report_pages import figure, results, fill_in, finished, build

E1, E2 = ('Ex 1: Melting points', 'Ex 2: Classifier')
CLASSIFIERS = ['LogisticRegression', 'RandomForest', 'SVC', 'MLP', 'HistGradientBoost']
NAMES = ['Logistic regression', 'Random forest', 'SVC', 'MLP', 'Hist. gradient boosting']
CSVS = ['ml_melting_point/predicted_melting_points_%s.csv' % m for m in ('lr', 'rf', 'mlp', 'null')]

items = [
    # ---- Exercise 1
    results(E1, 'Three trained models and the null model',
            [finished('ml_melting_point/%s.out' % m, 'Coefficient of Determination') for m in ('lr', 'rf', 'mlp', 'null')],
            'cd ml_melting_point; sbatch lr.sh, rf.sh, mlp.sh; python melting_point_null.py > null.out'),
    figure(E1, 'True against predicted melting point', 'ml_melting_point/mp_correlation.png', 'cd ml_melting_point  and  python plot.py',
           data=CSVS, write=['Circle where the models fail most.']),
    fill_in(E1, 'Melting point models', ['model', 'MAE (K)', 'MSE (K²)', 'R²', 'best hyperparameters'],
            [['Null'], ['Linear (ridge)'], ['Random forest'], ['MLP']], widths=[0.2, 0.13, 0.13, 0.12, 0.42]),
    fill_in(E1, 'Ten most important descriptors of your best model', ['descriptor', 'what it measures'], [[''] for i in range(10)],
            widths=[0.4, 0.6]),
    fill_in(E1, 'A molecule from the literature', ['quantity', 'value'],
            [['paper'], ['SMILES'], ['experimental melting point (K)'], ['predicted melting point (K)'], ['difference (K)']],
            note='Attach the page of the paper that gives the melting point.', widths=[0.4, 0.6]),
    # ---- Exercise 2
]
for name, label in zip(CLASSIFIERS, NAMES):
    items.append(results(E2, '%s trained and tested' % label,
                         [finished('ml_classifier/%s.out' % name, 'Classifier Performance on Secondary')],
                         'cd ml_classifier  and  sbatch %s.sh' % name))
items += [
    fill_in(E2, 'Scores on the primary test set', ['model', 'accuracy', 'precision', 'recall', 'F1', 'training accuracy', 'time (s)'],
            [[n] for n in NAMES], widths=[0.28, 0.12, 0.12, 0.11, 0.09, 0.17, 0.11]),
    fill_in(E2, 'Scores on the secondary test set', ['model', 'accuracy', 'precision', 'recall', 'F1'], [[n] for n in NAMES],
            note='Which model would you choose, and why?'),
    fill_in(E2, 'Best hyperparameters', ['model', 'best parameters'], [[n] for n in NAMES],
            note='SVC uses fixed settings: C = 1, RBF kernel.', widths=[0.3, 0.7]),
    fill_in(E2, 'Five most important descriptors', ['rank', 'Logistic regression', 'Random forest', 'MLP'],
            [[str(i)] for i in range(1, 6)], widths=[0.1, 0.3, 0.3, 0.3]),
]

build(4, 'Machine learning', items)
