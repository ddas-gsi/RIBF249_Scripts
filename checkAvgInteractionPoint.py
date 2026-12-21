#!/usr/bin/env python3

# to generate average intercation points from simulation to feed into data analysis

import os
import re
import numpy as np
import pandas as pd
import plotly.graph_objects as go

# --- Set exact file paths here ---
file_dali = "/home/localadmin_ddas/software/hypatia-sim/temp/dali_coordinates_20251010.dat"
file_hypatia = "/home/localadmin_ddas/software/hypatia-sim/temp/HypatiaAverageInteractionPoint.out.Gamma25.2"

if not os.path.exists(file_dali):
    file_dali = "dali_coordinates_20251010.dat"
if not os.path.exists(file_hypatia):
    file_hypatia = "HypatiaAverageInteractionPoint.out.Gamma25.2"

print(f"Loading DALI coordinates from: {file_dali}")
dali_dict = {}
dali_pattern = re.compile(r"Average\.Position\.([XYZ])\.(\d+):\s*([-\d.]+)")

with open(file_dali, "r") as f:
    for line in f:
        match = dali_pattern.search(line)
        if match:
            axis = match.group(1).lower()
            det_id = int(match.group(2))
            val = float(match.group(3))
            if det_id not in dali_dict:
                dali_dict[det_id] = {}
            dali_dict[det_id][axis] = val

df_dali = pd.DataFrame.from_dict(dali_dict, orient="index")
df_dali.index.name = "detID"
df_dali = df_dali.rename(columns={"x": "x_dali", "y": "y_dali", "z": "z_dali"})

print(f"Loading Hypatia interaction points from: {file_hypatia}")
df_hyp = pd.read_csv(
    file_hypatia,
    sep=r"\s+",
    header=None,
    names=["detID", "numOfEvents", "x_hyp", "y_hyp", "z_hyp"],
    comment="#",
)
df_hyp["detID"] = df_hyp["detID"].astype(int)
df_hyp = df_hyp.set_index("detID")

# Merge on detID
df = df_dali.join(df_hyp, how="inner").reset_index()

# Calculate spatial differences: Hypatia - DALI
df["dx"] = df["x_hyp"] - df["x_dali"]
df["dy"] = df["y_hyp"] - df["y_dali"]
df["dz"] = df["z_hyp"] - df["z_dali"]
df["dr"] = np.sqrt(df["dx"] ** 2 + df["dy"] ** 2 + df["dz"] ** 2)

print(f"Matched {len(df)} detector channels. Generating plot...")

# Build plot matching your working style
fig = go.Figure()

fig.add_trace(
    go.Scatter(
        x=df["detID"],
        y=df["dx"],
        mode="markers",
        name="ΔX (Simulation - Expt)",
        marker=dict(color="blue", size=6),
        hovertemplate="DetID: %{x}<br>ΔX: %{y:.3f} cm<extra></extra>",
    )
)

fig.add_trace(
    go.Scatter(
        x=df["detID"],
        y=df["dy"],
        mode="markers",
        name="ΔY (Simulation - Expt)",
        marker=dict(color="green", size=6),
        hovertemplate="DetID: %{x}<br>ΔY: %{y:.3f} cm<extra></extra>",
    )
)

fig.add_trace(
    go.Scatter(
        x=df["detID"],
        y=df["dz"],
        mode="markers",
        name="ΔZ (Simulation - Expt)",
        marker=dict(color="red", size=6),
        hovertemplate="DetID: %{x}<br>ΔZ: %{y:.3f} cm<extra></extra>",
    )
)

# fig.add_trace(
#     go.Scatter(
#         x=df["detID"],
#         y=df["dr"],
#         mode="markers",
#         name="|ΔR| Total Shift",
#         marker=dict(color="purple", size=6, symbol="diamond"),
#         hovertemplate="DetID: %{x}<br>|ΔR|: %{y:.3f} cm<extra></extra>",
#     )
# )

fig.add_hline(y=0, line_dash="dash", line_color="black", opacity=0.6)

fig.update_layout(
    title="Position Differences (Hypatia - DALI) vs Detector ID",
    xaxis_title="Detector ID",
    yaxis_title="Position Difference (cm)",
    width=1200,
    height=600,
    template="plotly_white",
)

fig.show()