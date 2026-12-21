import numpy as np
import matplotlib.pyplot as plt

# Energy in keV, Intensity (fractional probabilities)
ba133_lines = {
    'energy_keV': np.array([30.8, 35.2, 81.0, 276.4, 302.8, 356.0, 383.8]),
    'intensity':  np.array([0.970, 0.230, 0.329, 0.0716, 0.183, 0.6205, 0.0894])
}

# Normalize intensities to create a discrete probability distribution
probabilities = ba133_lines['intensity'] / np.sum(ba133_lines['intensity'])

def generate_ba133_gammas_gaussian(n_events, fwhm_at_356=25.0):
    """
    Samples discrete gamma/X-ray energies from Ba-133 decay scheme 
    and applies energy-dependent Gaussian resolution smearing.
    
    Parameters:
        n_events (int): Number of gamma events to simulate.
        fwhm_at_356 (float): Full Width at Half Maximum (keV) at 356 keV.
                             (Default 25 keV corresponds to ~7% FWHM for NaI/DALI)
    """
    # 1. Discrete sampling of primary energy lines based on intensities
    sampled_discrete = np.random.choice(
        ba133_lines['energy_keV'], 
        size=n_events, 
        p=probabilities
    )
    
    # 2. Calculate energy-dependent standard deviation (sigma = FWHM / 2.355)
    #    Resolution scales proportional to sqrt(E)
    sigma = (fwhm_at_356 * np.sqrt(sampled_discrete / 356.0)) / 2.355
    
    # 3. Apply Gaussian distribution smearing
    smeared_energies = np.random.normal(loc=sampled_discrete, scale=sigma)
    
    return smeared_energies

# Generate 1,000,000 events with Gaussian distribution
n_events = 1_000_000
smeared_events = generate_ba133_gammas_gaussian(n_events, fwhm_at_356=25.0)

# Plotting the Gaussian-broadened spectrum
plt.figure(figsize=(11, 6))
bins = np.linspace(0, 450, 451)  # 1 keV bin width

plt.hist(smeared_events, bins=bins, color='crimson', alpha=0.75, edgecolor='none')
plt.xlabel('Energy (keV)', fontsize=12)
plt.ylabel('Counts / 1 keV bin', fontsize=12)
plt.title('Simulated Ba-133 Spectrum with Gaussian Energy Resolution ($10^6$ Events)', fontsize=14)
plt.grid(True, linestyle='--', alpha=0.5)

plt.tight_layout()
plt.savefig('ba133_gaussian_spectrum.png', dpi=300)
plt.show()