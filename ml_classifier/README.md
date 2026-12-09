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

## Python environment (once)
The job scripts use a private Python environment, `~/simenv`, that has scikit-learn. Create it once on the **login node** (it needs internet, so it cannot be done inside a job):
```bash
bash ../install_python_env.sh
```
If a job fails with `numpy.dtype size changed` or an import error from `.local`, you have an old `pip install --user` of scikit-learn that clashes with the cluster. Remove it with `pip uninstall scikit-learn` (or delete `~/.local/lib/python3.11/site-packages/sklearn*`); the job scripts also ignore `~/.local` by setting `PYTHONNOUSERSITE=1`.

## How to run
Unzip the data once. The scripts expect `positive_training.csv`, `negative_training.csv` and `testset.csv`:
```bash
gunzip -k positive_training.csv.gz negative_training.csv.gz testset.csv.gz
```
Edit the `--account` line in each `.sh` file to your own allocation before submitting. The `.sh` files are Slurm job scripts; submit one with `sbatch name.sh` and check progress with `squeue -u $USER`.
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
