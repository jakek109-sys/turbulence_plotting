import matplotlib.pyplot as plt
import matplotlib.colors as mcolors
from matplotlib.animation import FuncAnimation
from matplotlib.colors import LogNorm
from field_types import *

import import_util as IU
import diagnostic_util as DU

import numpy as np

NAME = None

def set_NAME(new_name):
    global NAME
    NAME= new_name

# method for plotting a 2D slice of a single frame.
# 
def plot_slice(frame_slice:np.ndarray, x_label:str, y_label:str):
    shape = np.shape(frame_slice)
    X = np.arange(-shape[0]/2, shape[0]/2)
    Y = np.arange(-shape[1]/2, shape[1]/2)

    U = frame_slice[:, :, 0]
    V = frame_slice[:, :, 1]

    X, Y = np.meshgrid(X, Y, indexing="ij")

    fig, ax = plt.subplots(1)

    q = ax.quiver(X, Y, U, V)
    ax.quiverkey(q, X=0.3, Y=1.1, U=10, label="IDK")
    ax.set_xlabel(f"${x_label}$")
    ax.set_ylabel(f"${y_label}$")

def plot_magnitude(scalar_field:np.ndarray, label:str, threshold:np.float64 = 1.0):
    shape = np.shape(scalar_field)
    X = np.arange(-shape[0]/2, shape[0]/2)
    Y = np.arange(-shape[1]/2, shape[1]/2)
    Z = np.arange(-shape[2]/2, shape[2]/2)

    X, Y, Z = np.meshgrid(X, Y, Z, indexing="ij")

    ### some thresholding to only get important structures
    
    std = np.std(scalar_field)
    mask = (scalar_field > 5*std) & (scalar_field < 6*std)


    # 3D plot
    fig = plt.figure(figsize=(10, 8))
    ax = fig.add_subplot(111, projection="3d")

    sc = ax.scatter(
        X[mask].ravel(),
        Y[mask].ravel(),
        Z[mask].ravel(),
        c=scalar_field[mask].ravel(),
        cmap="inferno",
        s=10
    )

    fig.colorbar(sc, ax=ax, label="Magnitude")

    ax.set_xlabel("X")
    ax.set_ylabel("Y")
    ax.set_zlabel("Z")
    ax.set_title(f"{NAME} - 3D Magnitude Field: {label}")

    plt.tight_layout()


def animate_slices(field, filename, fieldlabel,
                   fps=10, dpi=150, vmin=None, vmax=None,
                   nlevels=10):
    """
    Animate XY slices of a 3D scalar field along the z direction,
    including contour lines for every slice.
    """

    field = np.asarray(field)

    if field.ndim != 3:
        raise ValueError("field must be a 3D array (nx, ny, nz)")

    nx, ny, nz = field.shape

    if vmin is None:
        vmin = np.nanmin(field)

    if vmax is None:
        vmax = np.nanmax(field)

    fig, ax = plt.subplots(figsize=(7, 6))

    # Initial slice
    data = field[:, :, 0].T

    im = ax.imshow(
        data,
        origin="lower",
        cmap="plasma",
        aspect="auto",
        vmin=vmin,
        vmax=vmax
    )

    # Initial contours
    levels = np.linspace(vmin, vmax, nlevels)
    contours = ax.contour(
        data,
        levels=levels,
        colors="white",
        linewidths=0.8,
        origin="lower"
    )

    cbar = fig.colorbar(im, ax=ax)
    cbar.set_label(fieldlabel)

    title = ax.set_title(f"{NAME} - {fieldlabel} XY slice at z = 0")
    ax.set_xlabel("x")
    ax.set_ylabel("y")

    def update(k):
        nonlocal contours

        data = field[:, :, k].T

        # Update image
        im.set_data(data)

        # Remove previous contours
        contours.remove()

        # Draw new contours
        contours = ax.contour(
            data,
            levels=levels,
            colors="white",
            linewidths=0.8,
            origin="lower"
        )

        title.set_text(
            f"{NAME} - {fieldlabel} XY slice at z = {k}"
        )

        return im, title

    anim = FuncAnimation(
        fig,
        update,
        frames=nz,
        interval=1000 / fps,
        blit=False
    )

    # Save animation
    if filename.endswith(".mp4"):
        anim.save(filename, writer="ffmpeg", fps=fps, dpi=dpi)

    elif filename.endswith(".gif"):
        anim.save(filename, writer="pillow", fps=fps, dpi=dpi)

    else:
        raise ValueError("Use .mp4 or .gif as output format")

    plt.close(fig)

    print(f"Animation saved to {filename}")

    return anim


def plot_spectra_3D(spectra):
    ny, nx, nz = np.shape(spectra)
    X = np.arange(0, nx)
    Y = np.arange(0, ny)
    
    X, Y = np.meshgrid(X, Y)
    
    Z_k = spectra[:, :, 0]
    Z_m = spectra[:, :, 1]

    # Plot the surface.
    fig, ax = plt.subplots(subplot_kw={"projection": "3d"})

    surf = ax.plot_surface(
        np.log(X), Y, np.log(Z_k),
        cmap="plasma",
        linewidth=0,
        antialiased=False
    )
    ax.set_xlabel("$log(k)$")
    ax.set_ylabel("frame")
    ax.set_zlabel("$log(E)$")

    ax.set_title(f"{NAME}")
    
    fig.colorbar(surf, ax=ax, shrink=0.7, pad=0.1)

def plot_spectra_2D(spectra):
    ny, nx, nz = np.shape(spectra)
    k = np.arange(0, nx)
    times = np.arange(0, ny)

    cmap = mcolors.LinearSegmentedColormap.from_list(
        'orange_blue',
        ["#E69926", "#69F1F1"],
        N=ny
    )

    colors = cmap(np.linspace(0, 1, ny))

    fig, ax = plt.subplots(1)
    for t in times:
        if t%25 == 0:
            label = f"time: {times[t]}"
            linestyle = "--"
            color = "red"
        else:
            label = None
            linestyle = "-"
            color = colors[t]
        
        ax.plot(k, spectra[t, :, 0], color=color, label=label, linestyle=linestyle)

    ax.set_xlabel("$k$")
    ax.set_ylabel("$E(k)$")
    ax.set_title(f"{NAME}")
    ax.loglog()
    ax.grid()
    ax.legend()

def plot_dissipation(pardirs, frame_number, nx, mhd):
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
            ax[1].plot(k, A*k**(2*nu), color = color, linestyle=":", label=r"$k^{2\nu}$")
    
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

#################################################
###             statistical plots             ###
#################################################

def plot_distribution_3D(f, velocities, threshold=0, slc = 32):
    vx, vy, vz = velocities

    # Get nonzero bins
    i, j, k = np.where(f > 0)

    # set mask, to exclude half the space
    mask = i > slc

    i = i[mask]
    j = j[mask]
    k = k[mask]

    # get the coordinates
    x, y, z = vx[i], vy[j], vz[k]
    density = f[i, j, k]

    # Colour scale limits
    vmin = density.min()
    vmax = np.percentile(density, 99)

    fig = plt.figure(figsize=(11, 9))
    ax = fig.add_subplot(111, projection="3d")

    scatter = ax.scatter(
        x, y, z,
        c=density,
        cmap="inferno",
        norm=LogNorm(vmin=vmin, vmax=vmax),
        s=15,
        alpha=0.8
    )

    ax.set_xlabel(r"$v_x$")
    ax.set_ylabel(r"$v_y$")
    ax.set_zlabel(r"$v_z$")
    ax.set_title("3D Velocity Distribution")

    fig.colorbar(
        scatter,
        ax=ax,
        label=r"$f(v_x,v_y,v_z)$",
        shrink=0.7,
        extend="max"
    )

    plt.tight_layout()