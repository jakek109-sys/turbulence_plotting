#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Thu Oct 29 16:22:35 2026

@author: j.keese
"""

import numpy as np
import matplotlib.pyplot as plt
from field_types import *

### ------------------------------------------------------- ###
###                         vorticity                       ###
### ------------------------------------------------------- ###

# method to get w from v (real to real)
def vorticity_rr(v:v_field, nx:int, L:np.float64 = 2*np.pi) -> v_field:
    dx = L/nx
    

    # slice v up into components
    vx:field    = v[:, :, :, 0]
    vy:field    = v[:, :, :, 1]
    vz:field    = v[:, :, :, 2]

    # initiate w field
    w:v_field   = np.zeros_like(v, dtype=np.float64)

    # get fourier transforms of the components
    kvx:field   = np.fft.fftn(vx)
    kvy:field   = np.fft.fftn(vy)
    kvz:field   = np.fft.fftn(vz)

    # get the corresponding k-vector components. Adjust if the box is not of the same dimension in all directions
    kx:np.ndarray       = 2*np.pi * np.fft.fftfreq(nx, d=dx)
    ky:np.ndarray       = kx 
    kz:np.ndarray       = kx

    # create meshfrids so we can iterate easily
    KX, KY, KZ = np.meshgrid(kx, ky, kz, indexing="ij")

    # calculate w = i(k x v)
    kwx: field          =  1j * (KZ * kvy - KY * kvz)
    kwy: field          = -1j * (KX * kvz - KZ * kvx)
    kwz: field          =  1j * (KX * kvy - KY * kvx)

    # transform w back to real space
    w[:, :, :, 0] = np.fft.ifftn(kwx).real
    w[:, :, :, 1] = np.fft.ifftn(kwy).real
    w[:, :, :, 2] = np.fft.ifftn(kwz).real

    return w

# get kw fom kv (fourier to fourier)
def vorticity_ii(kv:v_field, nx:int, L:np.float64 = 2*np.pi) -> v_field:
    # define grid spacing
    dx = L/nx

    # slice kv up into components
    kvx:field    = kv[:, :, :, 0]
    kvy:field    = kv[:, :, :, 1]
    kvz:field    = kv[:, :, :, 2]

    # initiate w field
    kw:v_field   = np.zeros_like(kv, dtype=np.complex128)

    # get the corresponding k-vector components. Adjust if the box is not of the same dimension in all directions
    kx:np.ndarray       = 2*np.pi * np.fft.fftfreq(nx, d=dx)
    ky:np.ndarray       = kx 
    kz:np.ndarray       = kx

    # create meshfrids so we can iterate easily
    KX, KY, KZ = np.meshgrid(kx, ky, kz, indexing="ij")

    # calculate w = i(k x v)
    kw[:, :, :, 0] =  1j * (KZ * kvy - KY * kvz)
    kw[:, :, :, 1] = -1j * (KX * kvz - KZ * kvx)
    kw[:, :, :, 2] =  1j * (KX * kvy - KY * kvx)

    return kw

# method to get w from kv (fourier to real)
def vorticity_ir(kv:v_field, nx:int, L:np.float64 = 2*np.pi) -> v_field:
    # get the vorticity components in fourier space
    kw = vorticity_ii(kv, nx, L)

    # transform w back to real space
    w = ift_field(kw)

    return w

# function to transform fourier field to real
def ift_field(kf:v_field) -> v_field:
    # slice kv up into components
    kfx:field    = kf[:, :, :, 0]
    kfy:field    = kf[:, :, :, 1]
    kfz:field    = kf[:, :, :, 2]

    # initiate w field
    f = np.zeroslike(kf, dtype=np.float64)
    # transform w back to real space
    f[:, :, :, 0] = np.fft.ifftn(kfx).real
    f[:, :, :, 1] = np.fft.ifftn(kfy).real
    f[:, :, :, 2] = np.fft.ifftn(kfz).real

    return f

### ------------------------------------------------------- ###
###                         velocity                        ###
### ------------------------------------------------------- ###
# method to get v from w (real to real)
# assumes div(v) = 0 and mean(v) = 0
def velocity_rr(w:v_field, nx:int, L:np.float64 = 2*np.pi) -> v_field:
    dx = L/nx

    # slice w up into components
    wx:field    = w[:, :, :, 0]
    wy:field    = w[:, :, :, 1]
    wz:field    = w[:, :, :, 2]

    # initiate v field
    v:v_field   = np.zeros_like(w)

    # get fourier transforms of the components
    kwx:field   = np.fft.fftn(wx)
    kwy:field   = np.fft.fftn(wy)
    kwz:field   = np.fft.fftn(wz)

    # get the corresponding k-vector components. Adjust if the box is not of the same dimension in all directions
    kx:np.ndarray       = 2*np.pi * np.fft.fftfreq(nx, d=dx)
    ky:np.ndarray       = kx 
    kz:np.ndarray       = kx

    # create meshfrids so we can iterate easily
    KX, KY, KZ = np.meshgrid(kx, ky, kz, indexing="ij")

    # get the square norm at all points and exclude |K|=0
    K2 = KX**2 + KY**2 + KZ**2
    K2[0, 0, 0] = 1.0

    # get v = i/k^2 (k x w)
    kvx: field          =  1j * (KZ * kwy - KY * kwz)   /K2
    kvy: field          = -1j * (KX * kwz - KZ * kwx)   /K2
    kvz: field          =  1j * (KX * kwy - KY * kwx)   /K2

    # transform v back into real space
    v[:, :, :, 0] = np.fft.ifftn(kvx).real
    v[:, :, :, 1] = np.fft.ifftn(kvy).real
    v[:, :, :, 2] = np.fft.ifftn(kvz).real

    return v

# method to get kv from kw (fourier to fourier)
# assumes div(v) = 0 and mean(v) = 0
def velocity_ii(kw:v_field, nx:int, L:np.float64 = 2*np.pi) -> v_field:
    dx = L/nx

    # slice w up into components
    kwx:field    = kw[:, :, :, 0]
    kwy:field    = kw[:, :, :, 1]
    kwz:field    = kw[:, :, :, 2]

    # initiate v field
    kv:v_field   = np.zeros_like(kw, dtype=np.complex128)

    # get the corresponding k-vector components. Adjust if the box is not of the same dimension in all directions
    kx:np.ndarray       = 2*np.pi * np.fft.fftfreq(nx, d=dx)
    ky:np.ndarray       = kx 
    kz:np.ndarray       = kx

    # create meshgrids so we can iterate easily
    KX, KY, KZ = np.meshgrid(kx, ky, kz, indexing="ij")

    # get the square norm at all points and exclude |K|=0
    K2 = KX**2 + KY**2 + KZ**2
    K2[0, 0, 0] = 1.0

    # get v = i/k^2 (k x w)
    kv[:, :, :, 0] =  1j * (KZ * kwy - KY * kwz)   /K2
    kv[:, :, :, 1] = -1j * (KX * kwz - KZ * kwx)   /K2
    kv[:, :, :, 2] =  1j * (KX * kwy - KY * kwx)   /K2

    return kv

# method to get v from kw (fourier to real)
# assumes div(v) = 0 and mean(v) = 0
def velocity_ir(kw:v_field, nx:int, L:np.float64 = 2*np.pi) -> v_field:
    # get the vorticity components in fourier space
    kv = vorticity_ii(kw, nx, L)

    # transform w back to real space
    v = ift_field(kv)

    return v


### ------------------------------------------------------- ###
###                       strain rate                       ###
### ------------------------------------------------------- ###

# method to get the strain rate tensor S_ij in real space
def strain_rate_tensor(v:v_field, nx:int, L:float = 2*np.pi) -> t_field:
    dx = L/nx
    vx: field = v[:, :, :, 0]
    vy: field = v[:, :, :, 1]
    vz: field = v[:, :, :, 2]

    # initiate kv field
    kv:v_field  = np.zeros_like(v, dtype=np.complex128)

    # get fourier transforms of the components
    kv[:, :, :, 0] = np.fft.fftn(vx)
    kv[:, :, :, 1] = np.fft.fftn(vy)
    kv[:, :, :, 2] = np.fft.fftn(vz)

    # get the corresponding k-vector components. Adjust if the box is not of the same dimension in all directions
    kx:np.ndarray       = 2*np.pi * np.fft.fftfreq(nx, d=dx)
    ky:np.ndarray       = kx 
    kz:np.ndarray       = kx

    # create meshfrids so we can iterate easily
    KX, KY, KZ = np.meshgrid(kx, ky, kz, indexing="ij")

    # complete k-position field
    K:p_field = [KX, KY, KZ]

    shape = v.shape

    # initiate strain rate tensor
    S:t_field   = np.zeros((*shape[:3], 3, 3), dtype=np.float64)

    # iterate trough both indices
    for i in range(3):
        for j in range(3):
            # this is just this component
            kS_ij = 0.5j * (K[i] * kv[:, :, :, j] + K[j] * kv[:, :, :, i])

            # transform it back in the same loop
            S[:, :, :, i, j] = np.fft.ifftn(kS_ij).real

    return S

# method to get scalar value S:S
def trace_strain_rate(S:t_field) -> field:
    shape = S.shape

    # initiate scalar trace field
    trace: field = np.zeros(shape[:3], dtype=np.float64)

    # iterate through i, j and calculate S_ij * S^ij
    for i in range(3):
        for j in range(3):
            trace += S[:, :, :, i, j] **2

    return trace

### ------------------------------------------------------- ###
###                        magnitudes                       ###
### ------------------------------------------------------- ###
def get_magnitude(f:v_field) -> field :
    fx: field   = f[:, :, :, 0]
    fy: field   = f[:, :, :, 1]
    fz: field   = f[:, :, :, 2]

    # return scalar magnitude field
    return np.sqrt(fx**2 + fy**2 + fz**2)

def get_SRT_trace(v:v_field, nx:int, L:float = 2*np.pi) -> field:
    S = strain_rate_tensor(v, nx, L)
    trace = trace_strain_rate(S)

    return trace


### ------------------------------------------------------- ###
###                     import transforms                   ###
### ------------------------------------------------------- ###

def compute_ift(field, nx):
    field_padded = np.pad(field, [[1, 0], [1, 0], [0, 0], [0, 0]])
    ift = np.fft.irfftn(np.fft.ifftshift(
        field_padded[:, :, :, :], axes=(0, 1)), axes=(0, 1, 2), s=(nx, nx, nx))
    return ift*np.size(ift[:, :, :, 0])


def compute_ft(field):
    ft = np.fft.rfftn(field, axes=(0, 1, 2))
    return np.fft.fftshift(ft, axes=(0, 1))/np.size(field[:, :, :, 0])

def compute_uncurl_divzero(field, res, N=2, lx=2*np.pi, ly=2*np.pi, lz=2*np.pi, ft=True):
    nx = res
    ny = res
    nz = res
    kx = np.arange(-int(nx/N)+1, int(nx/N)) * 2*np.pi/lx
    ky = np.arange(-int(ny/N)+1, int(ny/N)) * 2*np.pi/ly
    kz = np.arange(0, int(nz/N)) * 2*np.pi/lz

    uncurl = np.zeros(np.shape(field), dtype=complex)
    for xi in range(len(kx)):
        kmx = kx[xi]
        for yi in range(len(ky)):
            kmy = ky[yi]
            for zi in range(len(kz)):
                kmz = kz[zi]
                k2 = kmx**2+kmy**2+kmz**2
                if k2 > 0:
                    uncurl[xi, yi, zi, 0] = complex(
                        0, 1) * (kmy*field[xi, yi, zi, 2] - kmz*field[xi, yi, zi, 1])/k2
                    uncurl[xi, yi, zi, 1] = complex(
                        0, 1) * (kmz*field[xi, yi, zi, 0] - kmx*field[xi, yi, zi, 2])/k2
                    uncurl[xi, yi, zi, 2] = complex(
                        0, 1) * (kmx*field[xi, yi, zi, 1] - kmy*field[xi, yi, zi, 0])/k2
                else:
                    uncurl[xi, yi, zi, 0] = complex(0, 0)
                    uncurl[xi, yi, zi, 1] = complex(0, 0)
                    uncurl[xi, yi, zi, 2] = complex(0, 0)
    if ft == True:
        return compute_ift(uncurl)
    else:
        return uncurl




if __name__ == "__main__":
    pass