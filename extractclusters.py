import pandas as pd

df = pd.read_csv("variable_cluster_assignments.csv")
clusters = df.groupby("neuron_cluster")["variable"].apply(list)

for cluster_id, variables in clusters.items():
    print(f"\nCLUSTER {cluster_id} - {len(variables)} variables:")
    print(variables)
