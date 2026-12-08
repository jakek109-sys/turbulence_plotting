import numpy as np
import struct
import os
import re
import pandas as pd

import fourier_util as FU



nvar_spectra = 25
nvar_bins = 3
bin_labels = ['k', 'kabs_sph', 'kabs_cyl']
spectra_labels = ['ek', 'em', 'maghel', 'crhel', 'kinhel', 'eflx', 'zp', 'zm', 'ekx', 'eky', 'ekz',
                  'ekr', 'emx', 'emy', 'emz', 'emr', 'zaxk', 'zaxm', 'epk', 'esk', 'epm', 'esm', 'crhelx', 'crhely', 'crhelz']

energy_labels = ['t', 'ek', 'ek_x', 'ek_y', 'ek_z', 'em', 'em_x', 'em_y', 'em_z', 'crhel', 'maghel',
                 'kinhel', '-ek_diss', '-ek_diss_x', '-ek_diss_y', '-ek_diss_z', '-ek_diss_dx',
                 '-ek_diss_dy', '-ek_diss_dz', '-em_diss', '-em_diss_x', '-em_diss_y', '-em_diss_z',
                 '-em_diss_dx', '-em_diss_dy', '-em_diss_dz', 'loss']


# -----------import mhdt files: energy/spectra/frames ---------------

# -*- coding: utf-8 -*-
"""
Created on Fri Feb  3 14:48:12 2023

@author: Raquel
"""


def import_mhdt(filename, filetype, nx, N=2, returnas='dict', ft=True, return_v=False, return_a=False, mhd=True):
    """
    function that can import spectra, energies or frames of simulations.

    Parameters
    ----------
    filename : string
        Path to file or directory where data is stored.
    filetype : string
        Which type of data should be loaded. Options: 'spectra','energy','frame'
    nx : resolution
        Resoultion of Simulation e.g.1024.
    N : int, optional
        Chooded type of dealising. N=2 for spherical dealising and N=3 for 3/2 dealising. The default is 2.
    returnas : string, optional
        How data should be returned. If 'dict' returns dictionary. Anything else retuns data as array.
        The default is 'dict'.
    ft : bool, optional
        If data should be transformed back to real space. The default is True.
    return_v : bool, optional
        Only relevant for 'frame' Mode. If returned data should be velocity data. The default is False.
    return_a : bool, optional
        Only relevant for 'frame' Mode. If returned data should be acceleration data. The default is False.
    mhd : bool, optional
        Only relevant for 'frame' Mode. If data is mhd data. The default is False.

    Returns
    -------
    return either as arrays or dictionary
    depending on filetype\n
    'spectra':
        if returnas = 'dict': s, dictionary\n
        else : t,bins,spectra
    'energy' :
        if returnas = 'dict': e, dictionary\n
        else : f
    'frame' : 4darray x_axis0"
nx = 64
        returns array representing whaterver inputs where given.
        Default is vorticity - if return_v=True velocity data, if return_a acceleration data 
        if 'ft'=True data in real space with shape (nx,nx,nx,3).

    """
    if filetype == 'spectra' or filetype == 'Spectra':
        f = open(filename, 'rb')
        block = f.read(4)
        t = struct.unpack('f', block)[0]
        rdata = np.zeros((nvar_spectra+nvar_bins)*int(nx/N))
        for i in range((nvar_spectra+nvar_bins)*int(nx/N)):
            block = f.read(4)
            rdata[i] = struct.unpack('f', block)[0]
        data = np.reshape(rdata, (int(nx/N), nvar_spectra+nvar_bins))
        bins = data[:, 0:nvar_bins]
        spectra = data[:, nvar_bins:nvar_bins+nvar_spectra]
        if returnas == 'dict':
            s = dict(zip(spectra_labels, spectra.T))
            s['t'] = t
            s['k'] = bins[:, 0]
            return s
        else:
            return t, bins, spectra
    elif filetype == 'energy' or filetype == 'Energy':
        f = np.loadtxt(filename)
        if returnas == 'dict':
            e = dict(zip(energy_labels, f.T))
            return e
        else:
            return f
    elif filetype == 'frame' or filetype == 'Frame':
        if mhd:
            nvar = 9
        else:
            nvar = 6

        # Assumes nx=ny=nz
        ny = nx
        nz = nx

        f = open(filename, 'rb')
        block = f.read(256*8)
        data = np.zeros((2*int(nx/N)-1, 2*int(ny/N)-1,
                        int(nz/N), nvar), dtype=complex)
        for j in range(nvar-3):
            rdata_var = np.zeros(
                int(2*(2*int(nx/N)-1)*(2*int(ny/N)-1)*int(nz/N)))
            for i in range(int(2*(2*int(nx/N)-1)*(2*int(ny/N)-1)*int(nz/N))):
                block = f.read(8)
                rdata_var[i] = struct.unpack('d', block)[0]
            rdata_var.dtype = complex
            data[:, :, :, j] = (np.reshape(
                rdata_var, (2*int(nx/N)-1, 2*int(ny/N)-1, int(nz/N))))

        if mhd and return_a:
            data[:, :, :, :3] = FU.compute_uncurl_divzero(data[:, :, :, :3], nx, N, ft=False)

        # move vorticity to next block
        data[:, :, :, nvar-3:nvar] = data[:, :, :, nvar-6:nvar-3]

        # get velocity
        data[:, :, :, nvar-6:nvar-3] = FU.compute_uncurl_divzero(data[:, :, :, nvar-3:nvar], nx, N, ft=False)
        
        if ft == True:
            ift = FU.compute_ift(data, nx)
            return ift
        else:
            return data


# ------------Open and plot Spectra, energies etc -----------------------
def open_spectra(filedir, nx, N=2, frame=''):
    n = len([f for f in os.listdir(filedir) if f.startswith(
        'Spectra'+frame) and os.path.isfile(os.path.join(filedir, f))])
    s = np.empty(n, dtype='object')
    t = np.zeros(n)
    i = 0
    for filename in os.listdir(filedir):
        f = os.fsdecode(filename)
        if f.startswith('Spectra'+frame):
            s[i] = import_mhdt(filedir+filename, 'spectra', nx, N)
            t[i] = s[i]['t']
            i = i+1
    ind = np.argsort(t)
    s = s[ind]
    return s

def open_all_spectra(filedir:str, nx:int, N:int=2):
    # get the files so we know how bi our array needs to be
    files = [f for f in os.listdir(filedir)
                 if f.startswith('Spectra')
                 #and f.endswith('0')       # This line only accounts for spectra.xxx.0000 and disregards all subframes
                 and os.path.isfile(os.path.join(filedir, f))
                 ]

    # sort for the two parts of the 000.0000 naming scheme
    files.sort(key=lambda x: int(x.split('.')[2]))
    files.sort(key=lambda x: int(x.split('.')[1]))
    
    s0 = import_mhdt(filedir + files[0], 'spectra', nx, N)

    n_f = len(files)
    n_k = len(s0["k"])
    
    # declare the array
    spectras = np.zeros([n_f, n_k, 2])

    # iterate through every file. Currently goes over the first file twice, but idc
    for i, file in enumerate(files):
        s_i = import_mhdt(filedir + file, 'spectra', nx, N)
        spectras[i, :, 0] = s_i['ek'] # get the kinetic energy
        spectras[i, :, 1] = s_i['em'] # get the magnetic energy

    return spectras

def open_energies(filedir,nx,N=2,returnas='dict'):

    n=len([f for f in os.listdir(filedir) if f.startswith('energy') and os.path.isfile(os.path.join(filedir, f))])

    t=np.zeros(n)
    order = np.zeros(n)

    i=0

    e=np.empty(n,dtype='object')

    maxdiags=0

    i=0
    
    for filename in os.listdir(filedir):
        f=os.fsdecode(filename)
        if f.startswith('energy'):
            #int(filename[-3:])
            e[i]=import_mhdt(filedir+filename,'energy',nx,returnas=0)
            maxdiags=max(maxdiags,np.shape(e[i])[1])
            order[i]=int(filename[-3:])
            i=i+1
    sort_ind=np.argsort(order)
    e=e[sort_ind]

    nt,diags=np.shape(e[0])

    if diags < maxdiags:

        er=np.pad(e[0],((0,0),(0,maxdiags-diags)),mode='constant',constant_values=0)

    else:

        er=e[0]

    for i in range(n-1):

        nt,ndiags=np.shape(e[i+1])

        if ndiags < maxdiags:

            er=np.concatenate((er,np.pad(e[i+1],((0,0),(0,maxdiags-diags)),mode='constant',constant_values=0)),axis=0)

        else:

            er=np.concatenate((er,e[i+1]),axis=0)

    if returnas=='dict':

        er=dict(zip(energy_labels,er.T))

    return er

def extract_parameters(file_path):
    """
    Extract nu and mu from paths such as:
    /home/results/hypervis/n128/nu2/4p8em7/
    """
    # match = re.search(r"/nu(\d+)/mu(\d+)p(\d+)em(\d+)/?", str(file_path))
    match = re.search(r"/nu(\d+)/(\d+)p(\d+)em(\d+)/?", str(file_path))

    if not match:
        raise ValueError(f"Invalid file path format: {file_path}")

    nu = int(match.group(1))
    mu = float(f"{match.group(2)}.{match.group(3)}e-{match.group(4)}")

    return nu, mu

# # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # #
###################################################################################
###     EXPORT      EXPORT      EXPORT      EXPORT      EXPORT      EXPORT      ###
###################################################################################
# # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # #

def write_hypervis_df(nx:int, nu:int, mu:np.float64, k0:int, filename:str = "hypervis_df.parquet", **kwargs):
    # Create a new entry
    new_entry = {
        "nx": nx,
        "nu": nu,
        "mu": mu,
        "k0": k0,
        **kwargs
    }

    new_df = pd.DataFrame([new_entry])
    
    # Read existing file or create a new DataFrame
    if os.path.exists(filename):
        df = pd.read_parquet(filename)

        mask = (
            (df["nx"] == nx) &
            (df["nu"] == nu) &
            (df["mu"] == mu) &
            (df["k0"] == k0)
        )

        if mask.any():
            idx = df.index[mask][0]

            # Update only the supplied values
            for key, value in new_entry.items():
                df.loc[idx, key] = value

        else:
            df = pd.concat([df, new_df], ignore_index=True)

    else:
        df = new_df

    return df

