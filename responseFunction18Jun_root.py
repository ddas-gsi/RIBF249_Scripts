#!/usr/bin/env python3

# this code is to fit FWHM = a*sqrt(E) function to detector sigma extracted from different sources
# we have two sets of source data, 18th Jun and 20th Jun. Check preperly the filenames
# Updated and better version for code responseFunction18Jun.py

import ROOT
import pandas as pd
import numpy as np

# Input files
df_Ba133 = pd.read_csv("/home/localadmin_ddas/Lustre/gamma/ddas/RIBF249/rootfiles/ddas/Calib/compareCalib/Ba133_0080_compare_SecOrdCalibration.csv")
df_Cs137 = pd.read_csv("/home/localadmin_ddas/Lustre/gamma/ddas/RIBF249/rootfiles/ddas/Calib/compareCalib/Cs137_0079_compare_SecOrdCalibration.csv")
df_Co60 = pd.read_csv("/home/localadmin_ddas/Lustre/gamma/ddas/RIBF249/rootfiles/ddas/Calib/compareCalib/C060_0077_compare_SecOrdCalibration.csv")
# df_Y88 = pd.read_csv("/home/localadmin_ddas/Lustre/gamma/ddas/RIBF249/rootfiles/ddas/Calib/compareCalib/Y88_0078_compare_SecOrdCalibration.csv")

ROOT.gROOT.SetBatch(True)

# Calibration energies
Epeaks = np.array([0, 356.0, 661.657, 1173.240, 1332.508],dtype=np.float64)
# Detector list
detID_source = pd.read_csv("./DetIDSourceFile.csv")
# Output ROOT file
rootfile = ROOT.TFile("EnergyResolution_18JunCalib.root","RECREATE")

# Output text files
fres_TSV = open("EnergyResFile_18JunCalib.tsv","w")
fres_TSV.write("DetID\tFit\tPow\tChi2\tNDF\tChi2Red\tFitStatus\n")
fres_DALI2 = open("DALI2EnergyRes_18JunCalib.txt","w")
fres_HYPATIA = open("HYPATIAEnergyRes_18JunCalib.txt","w")

fres_DALI2.write("FWHM \t 1 \n")
fres_HYPATIA.write("FWHM \t 1 \n")

# ROOT TTree to save all fit information
from array import array
tree = ROOT.TTree("EnergyResolution","Energy Resolution Fit Results")

detID_tree = array('i', [0])
fit_tree = array('d', [0.0])
pow_tree = array('d', [0.5])
chi2_tree = array('d', [0.0])
ndf_tree = array('i', [0])
chi2red_tree = array('d', [0.0])
status_tree = array('i', [0])

tree.Branch("DetID",detID_tree,"DetID/I")
tree.Branch("Fit",fit_tree,"Fit/D")
tree.Branch("Pow",pow_tree,"Pow/D")
tree.Branch("Chi2",chi2_tree,"Chi2/D")
tree.Branch("NDF",ndf_tree,"NDF/I")
tree.Branch("Chi2Red",chi2red_tree,"Chi2Red/D")
tree.Branch("FitStatus",status_tree,"FitStatus/I")

# Detector numbering
DALI2_detID = 1
HYP_detID = 1

det_dir = rootfile.mkdir("Det_Fits")
# Loop over detectors
for detID in detID_source.DetID:

    print(f"Processing DetectorID {detID}")

    try:
        # Get Sigma values
        peakSigmas_detID = np.array([0, 
            df_Ba133.loc[df_Ba133["DetectorID"] == detID,"Sigma2"].values[0],
            df_Cs137.loc[df_Cs137["DetectorID"] == detID,"Sigma1"].values[0],
            df_Co60.loc[df_Co60["DetectorID"] == detID,"Sigma1"].values[0],
            df_Co60.loc[df_Co60["DetectorID"] == detID,"Sigma2"].values[0]], dtype=np.float64)
        
        peakFWHM_detID = 2.35 * peakSigmas_detID    # 2.35 intentionally used because simulation code divides by 2.35
        # peakFWHM_detID = 1. * peakSigmas_detID    # for test with sigma values only
        # Create ROOT TGraph
        graph = ROOT.TGraph(len(Epeaks),Epeaks,peakFWHM_detID)
        graph.SetName(f"Det_{detID}_Graph")
        graph.SetTitle(f"Detector {detID};Energy (keV);FWHM (keV)")
        graph.SetMarkerStyle(20)
        graph.SetMarkerSize(1.0)
        # Define ROOT fit function
        # FWHM = a * sqrt(E)
        fit_func = ROOT.TF1(f"Det_{detID}_Fit","[0]*sqrt(x)",0.0,1800.0)
        fit_func.SetParName(0,"a")
        # Initial guess
        fit_func.SetParameter(0,0.04)
        # ROOT FIT
        fit_result = graph.Fit(fit_func,"SR")  # "R" = use fit range, "S" = return TFitResultPtr
        # ROOT fit status
        fit_status = int(fit_result)
        # Get fit parameters
        a_fit = fit_func.GetParameter(0)
        # Get ROOT fit statistics
        chi2 = fit_func.GetChisquare()
        ndf = fit_func.GetNDF()

        if ndf > 0:
            chi2_red = chi2 / ndf
        else:
            chi2_red = 0.0

        # Print fit information
        print(f"DetID = {detID:3d}  " f"a = {a_fit:.6f}  " f"Chi2 = {chi2:.5f}  " f"NDF = {ndf}  " f"Chi2/NDF = {chi2_red:.5f}  " f"Status = {fit_status}")
        # det_dir = rootfile.mkdir(f"Det_{detID}")  # make directory for each detector
        det_dir.cd()
        # Save graph
        graph.Write()
        # Save fitted function
        # fit_func.Write()
        # Save TFitResult
        # fit_result.Write(f"Det_{detID}_FitResult")
        # Return to ROOT file top level
        rootfile.cd()
        # Fill summary TTree
        detID_tree[0] = int(detID)
        fit_tree[0] = a_fit
        pow_tree[0] = 0.5
        chi2_tree[0] = chi2
        ndf_tree[0] = ndf
        chi2red_tree[0] = chi2_red
        status_tree[0] = fit_status

        tree.Fill()
        # Save TSV
        fres_TSV.write(f"{detID}\t" f"{a_fit:.3f}\t" f"{0.5}\t" f"{chi2:.4f}\t" f"{ndf}\t" f"{chi2_red:.4f}\t" f"{fit_status}\n")
        # DALI2 / HYPATIA files
        if detID < 300:
            fres_DALI2.write(f"{DALI2_detID}\t" f"{a_fit:.3f}\t" f"{0.5}\n")
            DALI2_detID += 1
        elif detID >= 300:
            fres_HYPATIA.write(f"{HYP_detID}\t" f"{a_fit:.3f}\t" f"{0.5}\n")
            HYP_detID += 1

    # Fit / data failure
    except Exception as e:
        print(f"Skipping DetectorID {detID}: {e}")
        a_fit = 0.0
        chi2 = 0.0
        ndf = 0
        chi2_red = 0.0

        # Use a non-zero status for failed processing
        fit_status = 999
        fres_TSV.write(f"{detID}\t" f"{a_fit:.3f}\t" f"{0.5}\t" f"{chi2:.4f}\t" f"{ndf}\t" f"{chi2_red:.4f}\t" f"{fit_status}\n")

        # DALI2 / HYPATIA
        if detID < 300:
            fres_DALI2.write(f"{DALI2_detID}\t" f"{a_fit:.3f}\t"f"{0.5}\n")
            DALI2_detID += 1
        elif detID >= 300:
            fres_HYPATIA.write(f"{HYP_detID}\t"f"{a_fit:.3f}\t"f"{0.5}\n")
            HYP_detID += 1


# Finish output
fres_HYPATIA.write("-1")

fres_HYPATIA.close()
fres_DALI2.close()
fres_TSV.close()

# Write TTree
rootfile.cd()
tree.Write()

# Close ROOT file
rootfile.Close()

print()
print("==============================================")
print("ROOT file written:")
print("EnergyResolution_18JunCalib.root")
print("==============================================")