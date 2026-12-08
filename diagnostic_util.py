import numpy as np
from field_types import *

def velocity_distribution(
    vector_field: np.ndarray,
    v_min: float = None,
    v_max: float = None,
    n_bins: int = 64,
    ) -> tuple[np.ndarray, np.ndarray]:

    if (v_min == None) or (v_max == None):
        v_max = np.max(np.abs(vector_field))
        v_min = -v_max

    # Flatten spatial dimensions, keeping the 3 velocity components
    velocities = vector_field.reshape(-1, 3)

    # Define velocity bin edges
    bins = np.linspace(v_min, v_max, n_bins + 1)

    # Calculate 3D velocity distribution
    f, edges = np.histogramdd(
        velocities,
        bins=(bins, bins, bins),
        density=False
    )

    # Calculate bin centers
    vx = 0.5 * (edges[0][:-1] + edges[0][1:])
    vy = 0.5 * (edges[1][:-1] + edges[1][1:])
    vz = 0.5 * (edges[2][:-1] + edges[2][1:])

    # mask = f > 0.0

    # f[~mask] = np.nan
    return f, (vx, vy, vz)


# the mu will cancel later on in P(k_0), but for p(k) we may as well keep it
def p_k(E_k:np.ndarray, k:np.ndarray, mu:np.float64, nu:int) -> np.ndarray:
    return mu * E_k * k**(2 * nu)

# get the spectral dissipation density p(k) = (1/e_total) mu k^2nu E(k) 
# and integral Dissipation rate P(k_0) = integral(0 to k_0) p(k)
# in P(k_0) th mu will cancel out. But we keep it in case we want to use p(k)
def P(spectrum:np.ndarray, mu:np.float64, nu:int) -> np.ndarray:
    # get the k values
    k:np.ndarray =  2 * np.pi * np.arange(0, len(spectrum))

    # get the k-local dissipation rates
    p:np.ndarray = np.zeros_like(spectrum)
    P:np.ndarray = np.zeros_like(spectrum)

    p = p_k(spectrum, k, mu, nu)

    print(f"{p = }")

    for i, p_val in enumerate(p):
        P[i] = np.sum(p[:i])

    return p / P[-1], P / P[-1]

##############################################
###               Derivatives              ###
##############################################

def win_avg_deriv(x:np.ndarray, y:np.ndarray, window:int) -> np.ndarray:
    dy = np.zeros_like(y)

    # get second order deriv throughout array
    for i, y in enumerate(y[1:-2]):
        dy[i] = (y[i+1] - y[i-1])/2     # we use, that dk = 1

    # edge cases
    dy[0] = y[1] - y[0]
    dy[-1] = y[-1] - y[-2]

    return dy




if __name__ == "__main__":
    velocity_distribution(np.zeros([100, 100, 100, 3]))