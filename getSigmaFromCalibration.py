#!/usr/bin/env python3

import ROOT
import pandas as pd
import numpy as np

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
detID_source = pd.read_csv("./DetIDSourceFile.csv")    # Detector list

df_source = df_Co60   # Using Co-60 as the source for sigma extraction
energies = Epeaks_Co60   # Corresponding energies for Co-60

inputRootFile = ROOT.TFile("/home/localadmin_ddas/Lustre/gamma/ddas/RIBF249/rootfiles/ddas/Calib/secondOrderCalib/secOrdCalibrated/Co60_burn_0090_SecOrdCalibrated_AmBe_Y2p.root","READ")    # Input ROOT file

rootfile = ROOT.TFile("/home/localadmin_ddas/Lustre/gamma/ddas/RIBF249/rootfiles/ddas/Calib/compareCalib/sigmaForSim/Co60_0090_compare_SecOrdCalib_sigmaForSim.root","RECREATE")    # Output ROOT file
saveCSV = open("/home/localadmin_ddas/Lustre/gamma/ddas/RIBF249/rootfiles/ddas/Calib/compareCalib/sigmaForSim/Co60_0090_compare_SecOrdCalib_sigmaForSim.csv","w")    # Output CSV file
saveCSV.write("DetectorID,Mean1,Sigma1,Mean2,Sigma2\n")  # Write header to output CSV

h2_en_id = inputRootFile.Get("en_id")   # Fetch the 2D histogram 

# Draw Canvas
c1 = ROOT.TCanvas("c1","c1",800,600)

for detID in detID_source.DetID:
    df_det = df_source[df_source["DetectorID"] == detID]
    if df_det.empty:
        continue

    sigma1 = df_det["Sigma1"].values[0]
    sigma2 = df_det["Sigma2"].values[0]
    mean1 = df_det["Mean1"].values[0]
    mean2 = df_det["Mean2"].values[0]

    # Find the corresponding bin on the DetectorID axis (X-axis)
    bin_x = h2_en_id.GetXaxis().FindBin(detID)

    # Project the Y-axis (Energy) for this specific detector bin
    hist_name = f"det_{detID}"
    h1_det = h2_en_id.ProjectionY(hist_name, bin_x, bin_x)
    h1_det.SetTitle(f"Co-60 Calibrated Energy - Det {detID};Energy (keV);Counts")

    # Verify projection has entries
    if h1_det.GetEntries() <= 100:
        continue

    h1_det.Rebin(5)
    h1_det.GetXaxis().SetRangeUser(0, 2000)  # Set the energy range for Co-60 peaks

    fitMin = energies[0] - 7 * sigma1
    fitMax = energies[1] + 7 * sigma2
    doubleGausBg = ROOT.TF1("doubleGausBg", "[0]*exp(-0.5*((x-[1])/[2])**2) + [3]*exp(-0.5*((x-[4])/[5])**2) + exp([6]+[7]*x)", fitMin, fitMax)
    doubleGausBg.SetParameters(1000, mean1, sigma1, 500, mean2, sigma2, 10, -0.01)  # Initial parameters:
    doubleGausBg.SetParLimits(2, 0.1, 200)  # Limit for sigma1
    doubleGausBg.SetParLimits(5, 0.1, 200)  # Limit for sigma2
    doubleGausBg.SetParLimits(1, energies[0] - 50, energies[0] + 50)  # Limit for mean1
    doubleGausBg.SetParLimits(4, energies[1] - 50, energies[1] + 50)  # Limit for mean2

    h1_det.Fit(doubleGausBg, "R")  # Fit the histogram with the double Gaussian + background function
    h1_det.Draw("")
    # h1_det.Draw("hist")  # Draw the histogram for visualization (optional)

    sig1 = doubleGausBg.GetParameter(2)
    sig2 = doubleGausBg.GetParameter(5)
    mean1 = doubleGausBg.GetParameter(1)
    mean2 = doubleGausBg.GetParameter(4)
    amp1 = doubleGausBg.GetParameter(0)
    amp2 = doubleGausBg.GetParameter(3)

    # Draw components of the fit
    gaus1 = ROOT.TF1("gaus1", "[0]*exp(-0.5*((x-[1])/[2])**2)", fitMin, fitMax)
    gaus1.SetParameters(amp1, mean1, sig1)
    gaus2 = ROOT.TF1("gaus2", "[0]*exp(-0.5*((x-[1])/[2])**2)", fitMin, fitMax)
    gaus2.SetParameters(amp2, mean2, sig2)
    expo = ROOT.TF1("expo", "exp([0]+[1]*x)", fitMin, fitMax)
    expo.SetParameters(doubleGausBg.GetParameter(6), doubleGausBg.GetParameter(7))
    gaus1.SetLineColor(ROOT.kBlue)
    gaus1.SetLineStyle(ROOT.kDashed)
    gaus2.SetLineColor(ROOT.kBlue)
    gaus2.SetLineStyle(ROOT.kDashed)
    expo.SetLineColor(ROOT.kBlue)
    expo.SetLineStyle(ROOT.kDashed)
    gaus1.Draw("same")
    gaus2.Draw("same")
    expo.Draw("same")

    
    
    # Write projection to output ROOT file
    rootfile.cd()
    c1.SetName(f"det_{detID}")
    c1.Write()  # Write the canvas to the ROOT file
    # h1_det.Write()


    c1.Update()  # Update the canvas to reflect the drawn histogram

    # Save details to CSV
    # saveCSV.write(f"{detID},{mean1},{sigma1},{mean2},{sigma2}\n")

# Close files when done
saveCSV.close()
rootfile.Close()
inputRootFile.Close()


        