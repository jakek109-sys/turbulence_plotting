"""
Created on Wed Dec 2 12:15:00 2026

@author: Jakob Keese

Here you can enter the parent directories and comment out any other. Moved to separate script to declutter the launcher
"""

results = "/home/radagast/j.keese/results/"

### trash files
# pardir = results + "trash/MHDkeese_noforce_3p9em3/"
# pardir = results + "trash/testMHDkeese_lowvis/"
# pardir = results + "trash/128_1p5em3_force/"
# pardir = results + "trash/break_integration_timestep/"
# pardir = results + "trash/test_forceamp/"
# pardir = results + "hypervis_2_8p8em3_f8em4/"
# pardir = results + "hypervis_2_7p7em5/"

### several different hyperviscosity runs
### nx = 128:

### nu = 1
# pardir = results + "hypervis/n64/nu1/8p8em3/"
# pardir = results + "hypervis/n64/nu1/3p9em3/"


### nu = 2
pardir = results + "hypervis/n64/nu2/1p4em5/"
# pardir = results + "hypervis/n64/nu2/5p0em6/"
# pardir = results + "hypervis/n64/nu2/6p2em6/"


# nu = 3
# pardir = results + "hypervis/n64/nu3/5p6em7/"
# pardir = results + "hypervis/n64/nu3/1p8em7/"
# pardir = results + "hypervis/n64/nu3/1p2em7/"
# pardir = results + "hypervis/n64/nu3/1p0em8/"

# nu = 4
# pardir = results + "hypervis/n64/nu4/2p2em8/"
# pardir = results + "hypervis/n64/nu4/6p3em9/"
# pardir = results + "hypervis/n64/nu4/3p7em9/"
# pardir = results + "hypervis/n64/nu4/1p6em11/"


### nx = 128:

# pardir = results + "hypervis/n128/nu1/1p5em3/"
# pardir = results + "hypervis/n128/nu2/4p8em7/"
# pardir = results + "hypervis/n128/nu3/1p5em10/"
# pardir = results + "hypervis/n128/nu4/4p9em14/"




pardirs = [
            results + "hypervis/n128/nu1/1p5em3/",
            results + "hypervis/n128/nu2/4p8em7/",
            results + "hypervis/n128/nu3/1p5em10/",
            results + "hypervis/n128/nu4/4p9em14/",
            results + "hypervis/n128/nu5/1p6em17/"
           ]

# pardirs = [
#             results + "hypervis/n128/nu2/4p8em7/",
#             results + "hypervis/n128/nu2/7p4em7/",
#             results + "hypervis/n128/nu2/9p9em7/"
#            ]

### Hypervis nu = 10 different mu
pardirs = [
            results + "hypervis/n128/nu10/7p1em35/",   # k0 = 55
            results + "hypervis/n128/nu10/1p0em28/"    # k0 = 25
           ]

# pardirs = [
            # results + "hypervis/n64/nu1/8p8em3/",
            # results + "hypervis/n64/nu1/3p9em3/",

            # results + "hypervis/n64/nu2/1p4em5/",
            # results + "hypervis/n64/nu2/5p0em6/",
            # results + "hypervis/n64/nu2/6p2em6/"

            # results + "hypervis/n64/nu3/5p6em7/",
            # results + "hypervis/n64/nu3/1p8em7/",
            # results + "hypervis/n64/nu3/1p2em7/",

            # results + "hypervis/n64/nu4/2p2em8/",
            # results + "hypervis/n64/nu4/6p3em9/",
            # results + "hypervis/n64/nu4/3p7em9/"
# ]

# pardirs = [results + "hypervis/n256/nu1/5p9em4/"]


### comment this out
pardir = None
# pardirs = []


# if everything is commented out, just use the pardir
if pardirs == []:
    pardirs = [pardir]

if pardir == None:
    pardir = pardirs[0]

def get_pardir():
    return pardir

def get_pardirs():
    return pardirs