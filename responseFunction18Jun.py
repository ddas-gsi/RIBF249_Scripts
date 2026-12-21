#!/usr/bin/env python3

# this code is to fit FWHM = a*sqrt(E) function to detector sigma extracted from different sources
# we have two sets of source data, 18th Jun and 20th Jun. Check preperly the filenames
# Updated and better code of this is here responseFunction18Jun_root.py

import pandas as pd
import numpy as np
import scipy.optimize as opt
from scipy.optimize import curve_fit
import matplotlib.pyplot as plt

# Before 50Ca-C-target >> 18-Jun-2025 >> Check and Compare SECOND Order Correction and Get response function ----------------
df_Ba133 = pd.read_csv("/home/localadmin_ddas/Lustre/gamma/ddas/RIBF249/rootfiles/ddas/Calib/compareCalib/Ba133_0080_compare_SecOrdCalibration.csv")
df_Cs137 = pd.read_csv("/home/localadmin_ddas/Lustre/gamma/ddas/RIBF249/rootfiles/ddas/Calib/compareCalib/Cs137_0079_compare_SecOrdCalibration.csv")
df_Co60 = pd.read_csv("/home/localadmin_ddas/Lustre/gamma/ddas/RIBF249/rootfiles/ddas/Calib/compareCalib/C060_0077_compare_SecOrdCalibration.csv")
# df_Y88 = pd.read_csv("/home/localadmin_ddas/Lustre/gamma/ddas/RIBF249/rootfiles/ddas/Calib/compareCalib/Y88_0078_compare_SecOrdCalibration.csv")

def funcFWHM_E(E, a):
    return a * np.sqrt(E)

E_fit = np.linspace(0, 3000, 500)
plt.figure(figsize=(12, 8))

detIDs = sorted(df_Co60["DetectorID"].unique())
detID_source = pd.read_csv("./DetIDSourceFile.csv")

fres_TSV = open("EnergyResFile_18JunCalib.tsv", "w")
fres_TSV.write("DetID\tFit\tPow\tChi2\tNDF\tChi2Red\n")

fres_DALI2 = open("DALI2EnergyRes_18JunCalib.txt", "w")
fres_HYPATIA = open("HYPATIAEnergyRes_18JunCalib.txt","w")
fres_DALI2.write("FWHM \t 1 \n")
fres_HYPATIA.write("FWHM \t 1 \n")

DALI2_detID=1
HYP_detID=1
Epeaks = np.array([0, 356.0, 661.657, 1173.240, 1332.508])
# for detID in detIDs:
for detID in detID_source.DetID:
    try:
        peakSigmas_detID = np.array([0, 
            df_Ba133.loc[df_Ba133["DetectorID"] == detID, "Sigma2"].values[0],
            df_Cs137.loc[df_Cs137["DetectorID"] == detID, "Sigma1"].values[0],
            df_Co60.loc[df_Co60["DetectorID"] == detID, "Sigma1"].values[0],
            df_Co60.loc[df_Co60["DetectorID"] == detID, "Sigma2"].values[0],])

        # peakFWHM_detID = 2.355*peakSigmas_detID # DON'T use 2.35
        peakFWHM_detID = 2.35*peakSigmas_detID   #*** 2.35 because in simulation code Dali2.cc or Hypatia.cc, it divides by 2.35

        popt, pcov = curve_fit(funcFWHM_E, Epeaks, peakFWHM_detID)
        a_fit = popt[0]
        peakFWHM_fit = funcFWHM_E(Epeaks, a_fit)        # Calculate fitted values at the measured energies
        residuals = peakFWHM_detID - peakFWHM_fit       # Residuals
        chi2 = np.sum(residuals**2)                     # Chi-square (unweighted)
        ndf = len(Epeaks) - len(popt)                   # Degrees of freedom
        chi2_red = chi2 / ndf                           # Reduced chi-square  
        sigma_fit = funcFWHM_E(E_fit, a_fit)
        plt.plot(E_fit, sigma_fit, alpha=0.4)
        # plt.scatter(Epeaks, peakFWHM_detID, s=10)  # Optional: plot points

        fres_TSV.write(f"{detID}\t {a_fit:.3f} \t {0.5} \t {chi2:.4f} \t {ndf} \t {chi2_red:.4f} \n")
        if detID < 300:
            fres_DALI2.write(f"{DALI2_detID}\t {a_fit:.3f} \t {0.5} \n")
            DALI2_detID=DALI2_detID+1
        elif detID >= 300:
            fres_HYPATIA.write(f"{HYP_detID}\t {a_fit:.3f} \t {0.5} \n")           
            HYP_detID = HYP_detID+1
    except:
        print(f"Skipping DetectorID {detID}")
        a_fit = 0
        fres_TSV.write(f"{detID}\t {a_fit:d} \t {0.5} \t {0} \t {0} \t {0} \n")

        if detID < 300:
            fres_DALI2.write(f"{DALI2_detID}\t {a_fit:d} \t {0.5} \n")
            DALI2_detID=DALI2_detID+1
        elif detID >= 300:
            fres_HYPATIA.write(f"{HYP_detID}\t {a_fit:d} \t {0.5} \n")           
            HYP_detID = HYP_detID+1
    
fres_HYPATIA.write(f"{-1}")
fres_HYPATIA.close()
fres_DALI2.close()
fres_TSV.close()

plt.xlabel('Energy (keV)')
plt.ylabel('Resolution (FWHM)')
plt.title('Energy Resolution Fits for All Detectors')
plt.grid()
plt.show()