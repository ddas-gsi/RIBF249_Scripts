#!/usr/bin/env python3

# to check the FWHM = a*sqrt(E) fits, for checking the parameter a as goodness of det-resolution

import argparse
import matplotlib.pyplot as plt
import plotly.graph_objects as go


def load_detector_data(filename):
	detector_ids = []
	parameter_a = []

	with open(filename, "r", encoding="utf-8") as data_file:
		for line in data_file:
			line = line.strip()
			if not line or line.startswith("#"):
				continue

			columns = line.replace(",", " ").split()
			if len(columns) < 2:
				continue

			try:
				detector_id = float(columns[0])
				value_a = float(columns[1])
			except ValueError:
				# Skip headers and other non-numeric lines.
				continue

			detector_ids.append(detector_id)
			parameter_a.append(value_a)

	if not detector_ids:
		raise ValueError(f"No detector data found in {filename!r}")

	ordered = sorted(zip(detector_ids, parameter_a))
	return zip(*ordered)


# def main():
# 	# parser = argparse.ArgumentParser(
# 	# 	description="Plot FWHM (parameter a) versus detector ID from a text file."
# 	# )
# 	# parser.add_argument("input_file", help="Text file with detID, a, and b columns")
# 	# args = parser.parse_args()

# 	# detector_ids, parameter_a = load_detector_data(args.input_file)

# 	input_file = "/home/localadmin_ddas/software/hypatia-sim/EventBuilder/input/DALI2plusResolution/DALI2EnergyRes_18JunCalib.txt"
# 	detector_ids, parameter_a = load_detector_data(input_file)

# 	plt.plot(detector_ids, parameter_a, marker="o", linestyle="-")
# 	plt.xlabel("Detector ID")
# 	plt.ylabel("FWHM (parameter a)")
# 	plt.title("FWHM vs Detector ID")
# 	plt.grid(True, alpha=0.3)
# 	plt.tight_layout()
# 	plt.show()

def main():
	input_file = "/home/localadmin_ddas/software/hypatia-sim/EventBuilder/input/DALI2plusResolution/DALI2EnergyRes_18JunCalib.txt"
	detector_ids, parameter_a = load_detector_data(input_file)

	fig = go.Figure(
		data=go.Scatter(
			x=detector_ids,
			y=parameter_a,
			mode="lines+markers",
			# mode="markers",
			hovertemplate="Detector ID: %{x}<br>FWHM (parameter a): %{y}<extra></extra>",
		)
	)
	fig.update_layout(
		title="FWHM vs Detector ID 18th Jun Calib",
		xaxis_title="Detector ID",
		yaxis_title="FWHM (parameter a)",
	)
	fig.write_html("fwhm_vs_detID_18Jun.html")
	fig.show()

if __name__ == "__main__":
	main()
