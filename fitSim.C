#include "TFile.h"
#include "TH1.h"
#include "TF1.h"
#include "TCanvas.h"
#include "TStyle.h"
#include "TLegend.h"
#include "TPaveStats.h"
#include "TMath.h"
#include <iostream>
#include <cmath>

// Global pointer for the simulation template
TH1F *g_h_sim = nullptr;

// Custom total fit model: Scaled Sim + Double Exponential
Double_t totalFitFunc(Double_t *x, Double_t *par)
{
    Double_t xx = x[0];

    // 1. Evaluate simulated spectrum using linear interpolation
    Double_t simValue = 0.0;
    if (g_h_sim)
    {
        simValue = g_h_sim->Interpolate(xx);
    }

    // Component 1: Scaled simulation yield
    Double_t simComp = par[0] * simValue;

    // Component 2: Low-Energy Exponential (Dominates below ~1000 keV)
    Double_t bkgLow = std::exp(par[1] + par[2] * xx);

    // Component 3: High-Energy Exponential (Dominates above ~1400 keV)
    Double_t bkgHigh = std::exp(par[3] + par[4] * xx);

    return simComp + bkgLow + bkgHigh;
}

void fitSim()
{
    // Enable stats box displaying Chi2, NDF, Parameters, Errors
    gStyle->SetOptFit(111);

    // TFile *f_exp = TFile::Open("~/Lustre/gamma/ddas/RIBF249/rootfiles/ddas/Calib/secondOrderCalib/secOrdCalibrated/Co60_burn_0077_SecOrdCalibrated_noY88.root", "READ");
    // TFile *f_sim = TFile::Open("~/Lustre/gamma/ddas/RIBF249Sim/reco/60CoReco.root", "READ");

    // TFile *f_exp = TFile::Open("~/Lustre/gamma/ddas/RIBF249/rootfiles/ddas/Calib/secondOrderCalib/secOrdCalibrated/Cs137_burn_0079_SecOrdCalibrated_noY88.root", "READ");
    // TFile *f_sim = TFile::Open("~/Lustre/gamma/ddas/RIBF249Sim/reco/137CsReco.root", "READ");

    TFile *f_exp = TFile::Open("~/Lustre/gamma/ddas/RIBF249/rootfiles/ddas/Calib/secondOrderCalib/secOrdCalibrated/Ba133_burn_0080_SecOrdCalibrated_noY88.root", "READ");
    TFile *f_sim = TFile::Open("~/Lustre/gamma/ddas/RIBF249Sim/reco/133BaReco.root", "READ");

    if (!f_exp || f_exp->IsZombie() || !f_sim || f_sim->IsZombie())
    {
        std::cerr << "Error opening ROOT files!" << std::endl;
        return;
    }

    TH1F *h_exp = (TH1F *)f_exp->Get("egamma");
    TH1F *h_sim = (TH1F *)f_sim->Get("energy");

    if (!h_exp || !h_sim)
    {
        std::cerr << "Error: Histograms not found!" << std::endl;
        return;
    }

    // Bin alignment check: Ensure simulation binning matches or supports interpolation
    // if (h_sim->Integral() > 0)
    // {
    //     h_sim->Scale(1.0 / h_sim->Integral());
    // }
    // if not doing sim scaling, then don't set this fitFunc->SetParLimits(0, 0.0, totalCounts * 2.0);

    g_h_sim = h_sim;

    // Set fitting range covering low-energy continuum, peaks (1173 & 1332), and high-energy tail
    Double_t fitMin = 160.0;
    Double_t fitMax = 1800.0;

    TF1 *fitFunc = new TF1("fitFunc", totalFitFunc, fitMin, fitMax, 5);
    fitFunc->SetParNames("SimScale", "LowExp_Const", "LowExp_Slope", "HighExp_Const", "HighExp_Slope");

    // -----------------------------------------------------------------------
    // INITIAL PARAMETER GUESSES & CONSTRAINTS
    // -----------------------------------------------------------------------
    // par[0]: Total integrated counts guess for simulation
    Double_t totalCounts = h_exp->Integral(h_exp->FindBin(fitMin), h_exp->FindBin(fitMax));
    fitFunc->SetParameter(0, totalCounts * 0.7); // Assume ~70% comes from signal response
    // fitFunc->SetParLimits(0, 0.0, totalCounts * 2.0);

    // par[1], par[2]: Low-Energy Background (steep decay)
    // Estimate constant in log-space: exp(par[1]) ~ 1000 -> par[1] ~ 7.0
    fitFunc->SetParameter(1, 7.0);
    fitFunc->SetParameter(2, -0.003);
    // fitFunc->SetParLimits(2, -0.05, -0.0005); // Force negative slope for low-E decay

    // par[3], par[4]: High-Energy Background (shallower decay for pile-up/cosmics)
    // Estimate constant in log-space: exp(par[3]) ~ 10 -> par[3] ~ 2.0
    fitFunc->SetParameter(3, 3.0);
    fitFunc->SetParameter(4, -0.001);
    // fitFunc->SetParLimits(4, -0.01, 0.0); // Shallow decay slope

    // -----------------------------------------------------------------------
    // EXECUTE FIT
    // -----------------------------------------------------------------------
    TCanvas *c1 = new TCanvas("c1", "Co-60 Simulation + Double Exp Fit", 1000, 750);
    // c1->SetLogy(); // Log scale allows clear visualization of background components

    h_exp->GetXaxis()->SetRangeUser(0, 2000);
    h_exp->SetTitle("^{60}Co Spectrum Fit;Energy [keV];Counts");
    h_exp->SetMarkerStyle(20);
    h_exp->SetMarkerSize(0.6);
    h_exp->Draw("E");

    // Perform Likelihood or standard Chi2 fit
    // "R" uses the range [fitMin, fitMax], "M" improves Minuit optimization
    h_exp->Fit(fitFunc, "R M");

    // -----------------------------------------------------------------------
    // OVERLAY INDIVIDUAL COMPONENTS
    // -----------------------------------------------------------------------
    // 1. Total Double Exponential Background
    TF1 *f_bkg_total = new TF1("f_bkg_total", "exp([0] + [1]*x) + exp([2] + [3]*x)", fitMin, fitMax);
    f_bkg_total->SetParameters(fitFunc->GetParameter(1), fitFunc->GetParameter(2),
                               fitFunc->GetParameter(3), fitFunc->GetParameter(4));
    f_bkg_total->SetLineColor(kBlue);
    f_bkg_total->SetLineWidth(2);
    f_bkg_total->SetLineStyle(2);
    f_bkg_total->Draw("SAME");

    // 2. Low-Energy Exponential Component
    TF1 *f_bkg_low = new TF1("f_bkg_low", "exp([0] + [1]*x)", fitMin, fitMax);
    f_bkg_low->SetParameters(fitFunc->GetParameter(1), fitFunc->GetParameter(2));
    f_bkg_low->SetLineColor(kCyan + 2);
    f_bkg_low->SetLineStyle(3);
    f_bkg_low->Draw("SAME");

    // 3. High-Energy Exponential Component
    TF1 *f_bkg_high = new TF1("f_bkg_high", "exp([0] + [1]*x)", fitMin, fitMax);
    f_bkg_high->SetParameters(fitFunc->GetParameter(3), fitFunc->GetParameter(4));
    f_bkg_high->SetLineColor(kMagenta);
    f_bkg_high->SetLineStyle(3);
    f_bkg_high->Draw("SAME");

    // 4. Scaled Simulated Response
    TH1F *h_sim_scaled = (TH1F *)h_sim->Clone("h_sim_scaled");
    h_sim_scaled->Scale(fitFunc->GetParameter(0));
    h_sim_scaled->SetLineColor(kGreen + 2);
    h_sim_scaled->SetLineWidth(2);
    h_sim_scaled->Draw("HIST SAME");

    // -----------------------------------------------------------------------
    // LEGEND & STATS
    // -----------------------------------------------------------------------
    TLegend *legend = new TLegend(0.55, 0.65, 0.88, 0.88);
    legend->SetBorderSize(1);
    legend->SetFillColor(0);
    legend->AddEntry(h_exp, "Expt Data", "lep");
    legend->AddEntry(fitFunc, "Total Fit (Sim + Bkg)", "l");
    legend->AddEntry(h_sim_scaled, "Simulated Response", "l");
    legend->AddEntry(f_bkg_total, "Total Double Exp Bkg", "l");
    legend->AddEntry(f_bkg_low, "Low-E Exp Bkg", "l");
    legend->AddEntry(f_bkg_high, "High-E Exp Bkg", "l");
    legend->Draw();

    c1->Update();
}