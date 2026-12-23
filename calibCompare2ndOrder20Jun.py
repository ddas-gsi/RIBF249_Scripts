#!/usr/bin/env python3

# This code plots the residuals for 2nd order calibration CHECK for different sources for 20th Jun

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
import scipy.optimize as opt
# import os
import pandas as pd
from scipy.optimize import curve_fit
import plotly.graph_objects as go

Epeaks_Ba133 = np.array([303.0, 356.0]) # 356.0 keV using this main peak
Epeaks_Cs137 = np.array([661.657])
Epeaks_Co60 = np.array([1173.240, 1332.508])
Epeaks_Y88 = np.array([898.047, 1836.090])
Epeaks_AmBe = np.array([4438.91]) # 4438.91 keV

#  Before 53Ca Be target RUN >> 20-Jun-2025 Compare
df_Ba133 = pd.read_csv("/home/localadmin_ddas/Lustre/gamma/ddas/RIBF249/rootfiles/ddas/Calib/compareCalib/Ba133_0091_compare_SecOrdCalibration.csv")
df_Cs137 = pd.read_csv("/home/localadmin_ddas/Lustre/gamma/ddas/RIBF249/rootfiles/ddas/Calib/compareCalib/Cs137_0092_compare_SecOrdCalibration.csv")
df_Co60 = pd.read_csv("/home/localadmin_ddas/Lustre/gamma/ddas/RIBF249/rootfiles/ddas/Calib/compareCalib/C060_0090_compare_SecOrdCalibration.csv")
df_Y88 = pd.read_csv("/home/localadmin_ddas/Lustre/gamma/ddas/RIBF249/rootfiles/ddas/Calib/compareCalib/Y88_0089_compare_SecOrdCalibration.csv")
df_Y88 = df_Y88[df_Y88["DetectorID"] >= 300]
df_AmBe = pd.read_csv("/home/localadmin_ddas/Lustre/gamma/ddas/RIBF249/rootfiles/ddas/Calib/compareCalib/AmBe_0117_compare_SecOrdCalibration.csv")
df_AmBe = df_AmBe[df_AmBe["DetectorID"] <= 300]

# Energy Differences (in percentage) for each peak
Ba133_EnergyDIff_p356 = df_Ba133["Mean2"] - Epeaks_Ba133[1]
Cs137_EnergyDIff_p661 = df_Cs137["Mean1"] - Epeaks_Cs137[0] 
Co60_EnergyDIff_p1173 = df_Co60["Mean1"] - Epeaks_Co60[0] 
Co60_EnergyDIff_p1332 = df_Co60["Mean2"] - Epeaks_Co60[1]
Y88_EnergyDIff_p898 = df_Y88["Mean1"] - Epeaks_Y88[0] 
Y88_EnergyDIff_p1836 = df_Y88["Mean2"] - Epeaks_Y88[1] 
AmBe_EnergyDIff_p4438 = df_AmBe["Mean3"] - Epeaks_AmBe[0]

fig = go.Figure()

fig.add_trace(go.Scatter(x=df_Ba133["DetectorID"],y=Ba133_EnergyDIff_p356,mode='markers',name='Ba133 (356.0 keV)',marker=dict(color='red'),hovertemplate='DetID: %{x} \t Ba133 356keV <br>' +'Energy Diff: %{y:.3f} keV<extra></extra>'))  # Ba133 - 356.0 keV
fig.add_trace(go.Scatter(x=df_Cs137["DetectorID"],y=Cs137_EnergyDIff_p661,mode='markers',name='Cs137 (661.657 keV)',marker=dict(color='blue'),hovertemplate='DetID: %{x} \t Cs137 661keV <br>' +'Energy Diff: %{y:.3f} keV<extra></extra>')) # Cs137 - 661 keV
fig.add_trace(go.Scatter(x=df_Co60["DetectorID"],y=Co60_EnergyDIff_p1173,mode='markers',name='Co60 (1173.240 keV)',marker=dict(color='purple'),hovertemplate='DetID: %{x} \t Co60 1173keV <br>' +'Energy Diff: %{y:.3f} keV<extra></extra>'))  # Co60 - 1173 keV
fig.add_trace(go.Scatter(x=df_Co60["DetectorID"],y=Co60_EnergyDIff_p1332,mode='markers',name='Co60 (1332.508 keV)',marker=dict(color='brown'),hovertemplate='DetID: %{x} \t Co60 1332keV <br>' +'Energy Diff: %{y:.3f} keV<extra></extra>'))  # Co60 - 1332 keV

fig.add_trace(go.Scatter(x=df_Y88["DetectorID"],y=Y88_EnergyDIff_p898,mode='markers',name='Y88 (898.047 keV)',marker=dict(color='green'),hovertemplate='DetID: %{x} \t Y88 898keV <br>' +'Energy Diff: %{y:.3f} keV<extra></extra>'))      # Y88 - 898 keV
fig.add_trace(go.Scatter(x=df_Y88["DetectorID"],y=Y88_EnergyDIff_p1836,mode='markers',name='Y88 (1836.090 keV)',marker=dict(color='orange'),hovertemplate='DetID: %{x} \t Y88 1836keV <br>' +'Energy Diff: %{y:.3f} keV<extra></extra>'))   # Y88 - 1836 keV

fig.add_trace(go.Scatter(x=df_AmBe["DetectorID"],y=AmBe_EnergyDIff_p4438,mode='markers',name='AmBe (4438.91 keV)',marker=dict(color='black'),hovertemplate='DetID: %{x} \t AmBe 4438keV <br>' +'Energy Diff: %{y:.3f} keV<extra></extra>'))   # AmBe - 4438 keV

fig.add_hline(y=0,line_dash="dash",line_color="red") # Zero line
fig.add_hline(y=+5,line_dash="dot",line_color="red") # y=+5 line; dashdot/longdashdot
fig.add_hline(y=-5,line_dash="dot",line_color="red") # y=-5 line; dashdot/longdashdot

fig.update_layout(title='Energy Difference (keV) for Different Sources, 20-Jun-2025, Second Order Calib',xaxis_title='Detector ID',yaxis_title='Energy Difference (keV)',width=1200,height=500,template='plotly_white', 
                  yaxis=dict(range=[-150, 150], dtick=10),
                  )
fig.write_html("20Jun_2ndOrder_Calib_Compare.html")
fig.show()
