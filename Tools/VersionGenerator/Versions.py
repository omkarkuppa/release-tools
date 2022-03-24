import re
import os

#
#opens up specific files to search for versions
#
root = os.getcwd()
BIOSVersion = ""
if os.path.exists(root + '/RocketLakeBoardPkg'):
    program = 'RocketLake'
    if os.path.exists(root + '/ClientOneSiliconPkg/SiPkg.dec'):
        SICVersion = open(root + "/ClientOneSiliconPkg/SiPkg.dec", "r")
    if os.path.exists(root + '/ClientOneSiliconPkg/SiPkg.dec.template'):
        SICVersion = open(root + "/ClientOneSiliconPkg/SiPkg.dec.template", "r")

    MrcVersion = open(root + "/ClientOneSiliconPkg/IpBlock/MemoryInit/Rkl/LibraryPrivate/PeiMemoryInitLib/Source"
                             "/Include/MrcVersion.h", "r")
    if os.path.exists(root + "/RocketLakeBoardPkg/BiosId.env"):
        BIOSVersion = open(root + "/RocketLakeBoardPkg/BiosId.env", "r")
    FSPVersion = open(root + "/RocketLakeFspPkg/RocketLakeFspPkg.dec")

if os.path.exists(root + '/TigerLakeBoardPkg'):
    program = 'TigerLake'
    if os.path.exists(root + '/ClientOneSiliconPkg/SiPkg.dec'):
        SICVersion = open(root + "/ClientOneSiliconPkg/SiPkg.dec", "r")
    if os.path.exists(root + '/ClientOneSiliconPkg/SiPkg.dec.template'):
        SICVersion = open(root + "/ClientOneSiliconPkg/SiPkg.dec.template", "r")

    MrcVersion = open(root + "/ClientOneSiliconPkg/IpBlock/MemoryInit/Tgl/LibraryPrivate/PeiMemoryInitLib/Source"
                             "/Include/MrcVersion.h", "r")
    if os.path.exists(root + "/TigerLakeBoardPkg/BiosId.env"):
        BIOSVersion = open(root + "/TigerLakeBoardPkg/BiosId.env", "r")
    FSPVersion = open(root + "/TigerLakeFspPkg/TigerLakeFspPkg.dec")

elif os.path.exists(root + '/CannonLakeSiliconPkg'):
    program = 'CannonLake'
    SICVersion = open(root + "/CannonLakeSiliconPkg/SiPkg.dec", "r")
    MrcVersion = open(root + "/CannonLakeSiliconPkg/SystemAgent/MemoryInitCfl/Library/Private/PeiMemoryInitLib"
                             "/Source/Include/MrcVersion.h", "r")
    if os.path.exists(root + "/CannonLakePlatSamplePkg/Tools/GenBiosId/BiosId.env"):
        BIOSVersion = open(root + "/CannonLakePlatSamplePkg/Tools/GenBiosId/BiosId.env", "r")
    FSPVersion = open(root + "/CannonLakeFspPkg/CannonLakeFspPkg.dec")

elif os.path.exists(root + '/IceLakeSiliconPkg'):
    program = 'IceLake'
    SICVersion = open(root + "/IceLakeSiliconPkg/SiPkg.dec", "r")
    MrcVersion = open(root + "/IceLakeSiliconPkg/SystemAgent/MemoryInit/LibraryPrivate/PeiMemoryInitLib/Source"
                             "/Include/MrcVersion.h", "r")
    if os.path.exists(root + "/IceLakePlatSamplePkg/Tools/GenBiosId/BiosId.env"):
        BIOSVersion = open(root + "/IceLakePlatSamplePkg/Tools/GenBiosId/BiosId.env", "r")
    FSPVersion = open(root + "/IceLakeFspPkg/IceLakeFspPkg.dec")
    
elif os.path.exists(root + "/CometLakeSiliconPkg"):
    program = 'CometLake'
    if os.path.exists(root + '/CometLakeSiliconPkg/SiPkg.dec'):
        SICVersion = open(root + "/CometLakeSiliconPkg/SiPkg.dec", "r")
    if os.path.exists(root + '/CometLakeSiliconPkg/SiPkg.dec.template'):
        SICVersion = open(root + "/CometLakeSiliconPkg/SiPkg.dec.template", "r")

    MrcVersion = open(root + "/CometLakeSiliconPkg/SystemAgent/MemoryInitCml/LibraryPrivate/PeiMemoryInitLib/Source"
                             "/Include/MrcVersion.h", "r")
    if os.path.exists(root + "/CometLakePlatSamplePkg/Tools/GenBiosId/BiosId.env"):
        BIOSVersion = open(root + "/CometLakePlatSamplePkg/Tools/GenBiosId/BiosId.env", "r")
    FSPVersion = open(root + "/CometLakeFspPkg/CometLakeFspPkg.dec")

elif os.path.exists(root + "/JasperLakeBoardPkg"):
    program = 'JasperLake'
    if os.path.exists(root + '/ClientOneSiliconPkg/SiPkg.dec'):
        SICVersion = open(root + "/ClientOneSiliconPkg/SiPkg.dec", "r")
    if os.path.exists(root + '/ClientOneSiliconPkg/SiPkg.dec.template'):
        SICVersion = open(root + "/ClientOneSiliconPkg/SiPkg.dec.template", "r")

    MrcVersion = open(root + "/ClientOneSiliconPkg/IpBlock/MemoryInit/Icl/LibraryPrivate/PeiMemoryInitLib/Source"
                             "/Include/MrcVersion.h", "r")
    if os.path.exists(root + "/JasperLakeBoardPkg/BiosId.env"):
        BIOSVersion = open(root + "/JasperLakeBoardPkg/BiosId.env", "r")
    FSPVersion = open(root + "/JasperLakeFspPkg/JasperLakeFspPkg.dec")

else:
    print('Implement new program in script.')

##########################################################################################
############################## BIOS Version Information ##################################
##########################################################################################
if BIOSVersion != "":
    bios_criteria = ["VERSION_MAJOR", "VERSION_MINOR"]
    bios_list = []
    for biosid in BIOSVersion:
        if biosid.startswith(tuple(bios_criteria)):
            splitbios = biosid.split(' = ')[-1].replace('\n', '')
            bios_list.append(splitbios)
    biosstring = ''
    for value, idx in zip(bios_list, range(len(bios_list))):
        biosstring += bios_list[idx] + '.'
    biosstring = biosstring[:-1]
    print('BIOS Version:\n\t' + biosstring)

##########################################################################################
########################### Silicon Version Information ##################################
##########################################################################################
silicon_criteria = ["gSiPkgTokenSpaceGuid.PcdSiliconInitVersionMajor", "gSiPkgTokenSpaceGuid.PcdSiliconInitVersionMinor", "gSiPkgTokenSpaceGuid.PcdSiliconInitVersionRevision",  "gSiPkgTokenSpaceGuid.PcdSiliconInitVersionBuild"]
SIC_major = "PcdSiliconInitVersionMajor"
SIC_revision = "PcdSiliconInitVersionRevision"
SIC_build = "PcdSiliconInitVersionBuild"
SIC_minor = "PcdSiliconInitVersionMinor"
siliconlist = []
sic_maj = ''
sic_min = ''
sic_rev = ''
sic_bld = ''
siliconlast = ''
for silicon in SICVersion:
    if silicon.startswith('['):
        siliconlast = silicon
    if silicon.startswith(tuple(silicon_criteria)):
        if program in siliconlast or 'PcdsFixedAtBuild,' in siliconlast:
            if SIC_major in silicon:
                sic_maj = silicon.split('|')[1].split('x')[1]
            if SIC_minor in silicon:
                sic_min = silicon.split('|')[1].split('x')[1]
            if SIC_revision in silicon:
                sic_rev = silicon.split('|')[1].split('x')[1]
            if SIC_build in silicon:
                sic_bld = silicon.split('|')[1].split('x')[1]

siliconlist.append(sic_maj)
siliconlist.append(sic_min)
siliconlist.append(sic_rev)
siliconlist.append(sic_bld)

siliconstring = ''
for value, idx in zip(siliconlist, range(len(siliconlist))):
    siliconstring += siliconlist[idx] + '.'
siliconstring = siliconstring[:-1] + '\n'
print('\nSilicon Version:\n\t' + siliconstring)

########################################################################################
############################# MRC Version Information ##################################
########################################################################################
mrclist = []
for mrcline in MrcVersion:
    if "version" in mrcline:
        if not 'MRC version' in mrcline:
            print('MRC Version:\n\t' + mrcline.split('/')[0].replace(',', '.'))

##########################################################################################
############################## FSP Version Information ###################################
##########################################################################################
FSP_revision = "PcdFspVersionRevision"
FSP_build = "PcdFspVersionBuild"
FSP_minor = "PcdFspVersionMinor"
fsp_list = []
fsp_min = ''
fsp_rev = ''
fsp_bld = ''
for fspline in FSPVersion:
    if FSP_minor in fspline:
        fsp_min = fspline.split('|')[1].split('x')[1]

    if FSP_revision in fspline:
        fsp_rev = fspline.split('|')[1].split('x')[1]

    if FSP_build in fspline:
        fsp_bld = fspline.split('|')[1].split('x')[1]

if fsp_min == '':
    fsp_min = sic_min
fsp_list.append(fsp_min)
fsp_list.append(fsp_rev)
fsp_list.append(fsp_bld)

fsp_string = ''
for value, idx in zip(fsp_list, range(len(fsp_list))):
    fsp_string += fsp_list[idx] + '.'
fsp_string = fsp_string[:-1] + '\n'
print('\nFSP Version:\n\t' + siliconstring.split('.')[0] + '.' + fsp_string)