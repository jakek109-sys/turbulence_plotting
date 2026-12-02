"""
Created on Wed May  5 13:48:39 2021

@author: Raquel
"""

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.colors as mcolors
from scipy.optimize import curve_fit
from matplotlib.animation import FuncAnimation
import struct
import os
import fourier_util as FU
import import_util as IU
import plot_util as PU
import diagnostic_util as DU
import directories


### Get the parent directories from the directories.py file. 
### This was done, to declutter, and be able to quickly access pardis without scrolling
pardir = directories.get_pardir()

pardirs = directories.get_pardirs()

# mhd flag. If 0, we do Navier-Stokes, if 1, we expect a magnetic field
mhd = 0

# frame number for the energy spectrum and real space slice
frame_number = "004"
nx = 256

# Bad practice. We get the name (here it is something like nu1) and send it to plottung_util. 
# If you comment this out, PU will use NAME = None
NAME = pardir.split('/')[-3:-2]
PU.set_NAME(NAME)

### flags for specific diagnostics-------------------
plotframe:          bool = 0
plotmagnitudes:     bool = 0
save_slice_mp4:     bool = 0

plotstatistical:    bool = 0

plotenergy:         bool = 0
plotspectrum:       bool = 1
plotspectra:        bool = 0
opt_vis:            bool = 0
### -------------------------------------------------


figure_number = 0

axis_dict = {
    "b_x": 0,
    "b_y": 1,
    "b_z": 2,
    "v_x": 3,
    "v_y": 4,
    "v_z": 5,
    "w_x": 6,
    "w_y": 7,
    "w_z": 8
    }

### Frame. Fields are (b), v, w

if plotframe or plotmagnitudes or plotstatistical:
    frame = IU.import_mhdt(pardir + f"frame.{frame_number}.strm", filetype="frame", nx=nx, return_v=True, mhd=mhd)
else:
    frame = None

if plotenergy or plotspectra or plotspectrum:
    ### Energy files
    # energy = import_mhdt(pardir + "diagoutput/" +f'energy.{frame_number}', filetype='energy', nx=nx)
    # or open all energy files in a directory
    energy = IU.open_energies(pardir + "diagoutput/", nx=nx)
else:
    energy = None


# %% -----------------------------------------------------------------------------------------------------------

def weird_func(x:np.ndarray, b:np.float64, d:np.float64) -> np.ndarray:
    return -np.log(b / np.exp(x) + d)

def weird_func2(x:np.ndarray, A:np.float64, a:np.float64, b:np.float64, c:np.float64, d:np.float64) -> np.ndarray:
    return -A* np.log(b / np.exp(a*x + c) + d)

def added_powers(x:np.ndarray, A:np.float64, a:np.float64, b:np.float64) -> np.ndarray:
    return A* x**a + A* x**b


#%% ------------------------------------------------------------------------------------------------------------
if plotframe:
    ### This can be used to plot a single slice from a single frame.
    # define and fetch the frame we want to get.
    # folder = pardir
    # frame = IU.import_mhdt(folder + f"frame.{frame_number}.strm", filetype="frame", nx=nx)
    
    # Name the two axis and the z position of the slice (slc). Uses the axis_dict to turn them into a number.
    # The _ is used for latex formatting in the axis labels of the quiver plot.
    x_axis = "v_x"
    y_axis = "v_y"
    slc = 1
    
    # Cut a slice from the entire 3D frame and pass it to the plot_slice method.
    # This line only needs moddification if you want slice along x or y direcion. 
    PU.plot_slice(frame_slice=frame[:, :, slc, [axis_dict[x_axis], axis_dict[y_axis]]],
               x_label=x_axis, y_label=y_axis)
# %% -----------------------------------------------------------------------------------------------------------
if plotmagnitudes:
    # folder = pardir
    # frame = IU.import_mhdt(folder + f"frame.{frame_number}.strm", filetype="frame", nx=nx, return_v=True, mhd=mhd)

    if mhd:
        b = frame[:, :, :, 0:2]
        v = frame[:, :, :, 3:5]
        w = frame[:, :, :, 6:8]

        b_mag = FU.get_magnitude(b)
    else:
        print("No magnetic field in Frame")
        v = frame[:, :, :, 0:3]
        w = frame[:, :, :, 3:6]

    v_mag = FU.get_magnitude(v)
    w_mag = FU.get_magnitude(w)
    srt_trace = FU.get_SRT_trace(v, nx=nx)

    x_axis = "v_x" 
    y_axis = "v_y"

    PU.plot_magnitude(w_mag, label="vorticity")
    PU.plot_magnitude(v_mag, label="velocity")
    PU.plot_magnitude(srt_trace, label="strain rate")
    PU.plot_magnitude(0.5 * w_mag**2, label="enstrophy")

    if save_slice_mp4:
        PU.animate_slices(w_mag, filename= pardir + frame_number + "vorticity.mp4", fieldlabel = "vorticity")
        PU.animate_slices(v_mag, filename= pardir + frame_number + "velocity.mp4", fieldlabel = "velocity")
        PU.animate_slices(srt_trace, filename= pardir + frame_number + "strainrate.mp4", fieldlabel = "strainrate")



# %% -----------------------------------------------------------------------------------------------------------
if plotstatistical:
    # folder = pardir
    # frame = IU.import_mhdt(folder + f"frame.{frame_number}.strm", filetype="frame", nx=nx, return_v=True, mhd=mhd)

    f, (vx, vy, vz) = DU.velocity_distribution(frame)
    print("distro fetched L:181")
    PU.plot_distribution_3D(f, (vx, vy, vz), slc= 32)

# %% -----------------------------------------------------------------------------------------------------------
# This was used for decaying turbulence. Not in use anymore
if plotenergy:
    # Open single energy.xxx file
    # folder = pardir + "diagoutput/"
    # #e = import_mhdt(folder+f'energy.{frame_number}', filetype='energy', nx=nx)
    
    # # or open all energy files in a directory
    # energy = IU.open_energies(folder, nx=nx)

    t = energy['t'] - energy['t'][0]

    E_t = energy['ek'] + energy['em']

    dE_k = np.abs(np.gradient(energy['ek'], t))
    dE_m = np.abs(np.gradient(energy['em'], t))
    dE_t = np.abs(np.gradient(E_t, t))

    ddE_k = np.abs(np.gradient(dE_t, t))

    func = weird_func
    # params_power, cov_power = curve_fit(added_powers, t[:20], E_t[:20])#, p0=[0.3, -2, -1])

    # params_other, cov_other = curve_fit(func, t[:20], E_t[:20])#, p0=[0.3, -2, -1])

    
    # e is a dictionary containing various entries such as time or kinetic energy (see labels defined at top of script)
    # lets plot the kinetic and magnetic energy for example:
    
    fig, ax = plt.subplots(1)

    ax.scatter(t, E_t, label='$E_\mathrm{kin}$')
    # ax.plot(np.exp(t[10:]), np.exp(added_powers(t[10:], *params_power)), label="added power fit", color="red")
    # ax.plot(np.exp(t), np.exp(func(t, *params_other)), label="weird fit", color="orange")
    # ax.plot(t, e['em'], label='$E_\mathrm{mag}$')
    # ax.scatter(t, e['em'] + e['em'], label = '$E_\mathrm{tot}$')

    # ax.plot(t, dE_k, label="$dE_k$")
    # ax.plot(t, e["-ek_diss"], label=r"$\varepsilon_k$")
    # # ax.plot(t, dE_m, label="$dE_m$")
    # # ax.plot(t, dE_t, label="$dE_t$")

    # ax.plot(t, ddE_k, label="$ddE_k$")
    
    if False:
        exponents = np.linspace(-6.0,0.0, 4)
        for exp_i in exponents:
            # the get the value of 1/t**exp for the first t valu (sadly not t=0 but t=10 o smth)
            t0 = e['t'][0]
            f0_i = t0**exp_i
            # calculate a normalizing factor to let the raph cross the actual energy        
            A = (e['ek'][0]) / (f0_i)
            ax.plot(e['t'], A * ((e['t'])**exp_i), color = "#A0A0A0")
    
    ax.legend()
    ax.set_xlabel('time')
    ax.set_ylabel('energy')
    ax.set_xscale('log')
    ax.set_yscale('log')

# %% -----------------------------------------------------------------------------------------------------------

if plotspectrum:
    # make one figure for all experiments
    fig, ax = plt.subplots(2)

    # iterate though all pardirs. Used to visualize Energy and dissipaion rates across multiple configurations
    for i, pardir in enumerate(pardirs):

        # get nu and mu from the dirctory
        nu, mu = IU.extract_parameters(pardir)

        # open single spectrum file
        # must be done for every experiment, so cannot be outsourced to beginning of code
        folder = pardir + "diagoutput/"
        s1 = IU.import_mhdt(folder + f'spectra/Spectra.{frame_number}.0000',
                        filetype='spectra', nx=nx)
        
        
        # set the k vectors (They are whole numbers, since L=2pi)
        k = s1['k']

        # get the spectral dissipation density p(k) = (1/e_total) mu k^2nu E(k) 
        # and integral Dissipation rate P(k_0) = integral(0 to k_0) p(k)
        p, P = DU.P(s1['ek'], mu = mu, nu = nu)

        # color magic so we can set all colors equal
        color = plt.rcParams['axes.prop_cycle'].by_key()['color'][i]


        # energy spectrum in te first panel
        ax[0].loglog(k, s1['ek'] * k**(5/3), label=fr'$\nu = {nu}, \mu = {mu:.1e}$', color = color)

        # dissipaion rate P(k_0)
        # spectral dissipation density is irrelevant i think
        # ax[1].plot(k, p, label=f'{NAME}: $p(k)$', linestyle=":")
        ax[1].plot(k, P, label=fr'$\nu={nu}, \mu = {mu:.1e}$: $P(k_0)$', color = color)

        # comparison with k^2nu. Seems good for large nu
        A = 1/(k[-1])**(2*nu)
        ax[1].plot(k, A*k**(2*nu), color = color, linestyle=":")

        # TODO: adjust the mhd case accordingly
        if mhd:
            ax[0].loglog(k, s1['em'] * k**(5/3), label='Emag')

    # generic formating
    ax[0].legend()
    ax[0].set_xlabel('$k$')
    ax[1].legend()
    ax[1].set_xlabel('$k$')
    
    ax[0].set_ylabel(r'$E_\mathrm{kin}$')
    ax[0].set_title("Energy-Spectrum")
    ax[0].grid()

    ax[1].set_ylabel(r'$P(k_0)$')
    ax[1].set_title("Dissipation rate")
    ax[1].set_xscale("log")
    # ax[1].set_yscale("log")
    ax[1].grid()

    fig.tight_layout()
    
# %% -----------------------------------------------------------------------------------------------------------

if plotspectra:
    s = IU.open_all_spectra(pardir + "diagoutput/spectra/", nx=nx)

    # you may want to exclude the first few frames, as here the spectra look shitty
    s = s[:, :, :]

    # surface plot - 3D
    PU.plot_spectra_3D(s)

    # Spectra plotted over another - 2D
    PU.plot_spectra_2D(s)


# %% -------------------------------------------------------------------------------------------------------------
# example of calculating optimal viscosity
if opt_vis:
    folder = pardir + "diagoutput/"
    e = IU.import_mhdt(folder+f'energy.{frame_number}', filetype='energy', nx=nx)
    
    # open all energie files in folder
    # e = open_energies(folder, nx=nx)
    
    # sort dictionary for correct times
    # e = dict(sorted(e.items(), key=lambda item: item[-1] )) ????????
    
    # calculate mean for time window
    t0 = 0
    t_end = 22
    # where() returns tuple with (index, length) -> [0] returns only important indices
    ind = np.where(e['t'] >= t0)[0]
    val = 0
    for i in ind:
        val += e['-ek_diss'][i]
    ek_diss_mean = val/len(ind)
    print('mean energy dissipation rate: ' + str(ek_diss_mean))
    
    # viscosity
    a = 0.38  # speherical dealiasing
    # a = 0.64 # 3/2-dealiasing
    L = 2*np.pi
    N = nx
    mu_min = a*((L/N)**4 * ek_diss_mean)**(1/3)
    
    print('minimum viscosity: ' + str(mu_min))
    
    # plot
    fig, ax = plt.subplots(1)
    ax.plot(e['t'], e['ek'], label='Ekin', marker='.', linestyle='')
    ax.plot(e['t'], e['-ek_diss'], label='$\\varepsilon$',
             marker='.', linestyle='')

    t0 = e['t'][0]
    t_end = e['t'][-1]
    ax.plot([t0, t_end], [ek_diss_mean, ek_diss_mean], c='k')
    ax.legend()
    ax.set_xlabel('time')


plt.show()

