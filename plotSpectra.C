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

void plotSpectra()
{
    int rebinFactor = 10;

    TFile *f_exp1 = TFile::Open("/home/localadmin_ddas/Lustre/gamma/ddas/RIBF249/rootfiles/ddas/pers/merged/pers_tr_in49Kout49K_2000_merged_zpos-0.3_tgate-55.root", "READ");
    TFile *f_exp2 = TFile::Open("/home/localadmin_ddas/Lustre/gamma/ddas/RIBF249/rootfiles/ddas/pers/merged/pers_tr_in49Kout49K_2000_merged_zpos-0.3_tgate-71.root", "READ");
    TFile *f_exp3 = TFile::Open("/home/localadmin_ddas/Lustre/gamma/ddas/RIBF249/rootfiles/ddas/pers/merged/pers_tr_in49Kout49K_2000_merged_zpos-0.3_tgate-32.root", "READ");
    TFile *f_exp4 = TFile::Open("/home/localadmin_ddas/Lustre/gamma/ddas/RIBF249/rootfiles/ddas/pers/merged/pers_tr_in49Kout49K_2000_merged_zpos-0.3_tgate-43.root", "READ");
    TFile *f_exp5 = TFile::Open("/home/localadmin_ddas/Lustre/gamma/ddas/RIBF249/rootfiles/ddas/pers/merged/pers_tr_in49Kout49K_2000_merged_zpos-0.3_tgate-33.root", "READ");

    TH1F *hexp1 = (TH1F *)f_exp1->Get("egamABdc_fwdAngle80");
    TH1F *hexp2 = (TH1F *)f_exp2->Get("egamABdc_fwdAngle80");
    TH1F *hexp3 = (TH1F *)f_exp3->Get("egamABdc_fwdAngle80");
    TH1F *hexp4 = (TH1F *)f_exp4->Get("egamABdc_fwdAngle80");
    TH1F *hexp5 = (TH1F *)f_exp5->Get("egamABdc_fwdAngle80");

    hexp1->Rebin(rebinFactor);
    hexp2->Rebin(rebinFactor);
    hexp3->Rebin(rebinFactor);
    hexp4->Rebin(rebinFactor);
    hexp5->Rebin(rebinFactor);

    TCanvas *c1 = new TCanvas("c1", "Experimental Spectrum", 1000, 750);
    hexp1->GetXaxis()->SetRangeUser(0, 5000);
    hexp1->SetTitle("^{49}K Au ");

    hexp1->SetLineColor(kBlack);
    hexp1->Draw("");
    hexp2->SetLineColor(kRed);
    hexp2->Draw("SAME");
    hexp3->SetLineColor(kBlue);
    hexp3->Draw("SAME");
    hexp4->SetLineColor(kGreen + 2);
    hexp4->Draw("SAME");
    hexp5->SetLineColor(kViolet - 1);
    // #7a21dd
    hexp5->Draw("SAME");

    TLegend *legend = new TLegend(0.65, 0.79, 0.75, 0.89);

    legend->SetBorderSize(1);
    legend->SetFillColor(0);
    legend->AddEntry(hexp1, "tGate -55", "l");
    legend->AddEntry(hexp2, "tGate -71", "l");
    legend->AddEntry(hexp3, "tGate -32", "l");
    legend->AddEntry(hexp4, "tGate -43", "l");
    legend->AddEntry(hexp5, "tGate -33", "l");
    legend->Draw();
    c1->SaveAs("/home/localadmin_ddas/Lustre/gamma/ddas/RIBF249/rootfiles/ddas/pers/compare_tgate_49K_Au.root");
}