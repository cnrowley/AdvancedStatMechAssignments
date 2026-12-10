# ml_melting_point

Machine learning **regression**: predict the **melting point (K)** of an organic molecule from its structure. Three models are compared with a null model that always predicts the average melting point.

## Files
| file | purpose |
|---|---|
| `melting_points.csv` | about 47,000 molecules: SMILES string, melting point `mp` and the data source |
| `descriptors.py` | turns a SMILES string into numbers (RDKit descriptors) |
| `melting_point_lr.py` / `lr.sh` | ridge (linear) regression |
| `melting_point_rf.py` / `rf.sh` | random forest |
| `melting_point_mlp.py` / `mlp.sh` | neural network (multi-layer perceptron) |
| `melting_point_null.py` | the baseline: always predicts the mean |
| `plot.py` | true against predicted melting point for all four models |
| `predict.py` | uses a saved model to predict a new molecule |

## Python packages
Nothing to install. Each job script builds a small temporary Python environment with scikit-learn (see `../job_env.sh`) when it starts, which takes under a minute, and discards it at the end. Do not use `pip install --user`: packages in `~/.local` can clash with the cluster's numpy and give errors such as `numpy.dtype size changed`. If you already did, remove them with `pip uninstall scikit-learn`; the job scripts ignore `~/.local` anyway.

## How to run
The `--account` line in each `.sh` file is already set to the course allocation (`rrg-crowley-ac`). The `.sh` files are Slurm job scripts; submit one with `sbatch name.sh` and check progress with `squeue -u $USER`.
```bash
sbatch lr.sh
sbatch rf.sh
sbatch mlp.sh
python melting_point_null.py       # takes seconds; the other three write lr.out, rf.out, mlp.out
python plot.py                     # after all four have run; writes mp_correlation.png and .pdf
```
Each model script prints MAE, MSE and R^2 on a 20% test set, lists the ten most important descriptors, and saves a model (`melting_point_*_model.joblib`).

On the cluster load first: `module load StdEnv/2023 scipy-stack/2023b python/3.11 gcc/12.3 rdkit/2023.09.3`.

## Predicting a new molecule
```bash
python predict.py --model melting_point_rf_model.joblib --smiles "CCO"
```

## What to look at
- MAE and R^2 of each model compared with the null model (R^2 = 0). How much better are they?
- In the plot, points on the diagonal are perfect. Where do the models fail (very high or very low melting points)?
- Which descriptors matter most? Is that chemically sensible (hydrogen bonding, symmetry, rings)?
- Melting point is hard to predict from a 2D structure. What is missing (crystal packing)?
