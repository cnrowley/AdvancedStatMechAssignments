# ml_classifier

Machine learning classification: is a molecule a **natural product** (label 1) or not (label 0)? Five scikit-learn models are trained on about 500,000 natural and 500,000 non-natural molecules, each described by molecular features (counts of atoms, rings, functional groups and so on).

## Files
| file | purpose |
|---|---|
| `positive_training.csv.gz`, `negative_training.csv.gz` | training data (tab-separated, gzip-compressed; decompress with `gunzip -k`) |
| `testset.csv.gz` | a second, independent test set |
| `LogisticRegression.py`, `RandomForest.py`, `SVC.py`, `MLP.py`, `HistGradientBoost.py` | one model each; each has a matching `.sh` job script |
| `descriptors.py` | computes the same features from a SMILES string (RDKit) |
| `predict.py` | uses a saved model to classify a new molecule |

## Python packages
Nothing to install. Each job script builds a small temporary Python environment with scikit-learn (see `../job_env.sh`) when it starts, which takes under a minute, and discards it at the end. Do not use `pip install --user`: packages in `~/.local` can clash with the cluster's numpy and give errors such as `numpy.dtype size changed`. If you already did, remove them with `pip uninstall scikit-learn`; the job scripts ignore `~/.local` anyway.

## How to run
Unzip the data once. The scripts expect `positive_training.csv`, `negative_training.csv` and `testset.csv`:
```bash
gunzip -k positive_training.csv.gz negative_training.csv.gz testset.csv.gz
```
The `--account` line in each `.sh` file is already set to the course allocation (`rrg-crowley-ac`). The `.sh` files are Slurm job scripts; submit one with `sbatch name.sh` and check progress with `squeue -u $USER`.
```bash
sbatch LogisticRegression.sh
sbatch RandomForest.sh
sbatch SVC.sh
sbatch MLP.sh
sbatch HistGradientBoost.sh
```
In each `.py` file, put your student number in `random_seed`. Each job writes a log (`<model>.out`) with accuracy, precision, recall and F1 for the training, validation and test sets and for the secondary test set. It also saves the model as `*_model.joblib`.

## Predicting a new molecule
```bash
python predict.py --model random_forest_model.joblib --smiles "CC(=O)Oc1ccccc1C(=O)O"
```
(on the cluster: `module load StdEnv/2023 scipy-stack/2023b python/3.11 gcc/12.3 rdkit/2023.09.3` first.)

## What to look at
- Training against test scores. A big gap means overfitting. Which model overfits most?
- Compare the models by accuracy, precision, recall and F1, and by training time.
- Why is the secondary test set a harder and more honest test than the validation set?
- Predict a few molecules you know (aspirin, caffeine, a drug of your choice). Do the answers make sense?
