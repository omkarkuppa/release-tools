'''
Binary Release Tool
This tool gathers FSP/BIOS Files needed for release

Args:
    Platform: Platform that being release
    Label: Label to release

Ex.
    GNRWS:
    py BinaryReleaseTool.py GNRWS 30.D.59

    LNL:
    py BinaryReleaseTool.py LNL 3221_92
'''
import sys
import os
import shutil
import argparse
from pathlib import Path

sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
from Common.UserConfig import *
from Common.PlatformConfig import *
from Common.Artifactory import *
from Common.ZipHelper import *


def SetupGcRelWorkspace(UserConfig, Platform, Label):
    '''
    Create GC Release Workspace and setups it up

    Args:
        UserConfig[in]: User Config settings
        Platform[in]: Platform of release
        Label[in]: Label of release
    
    Return:
        Workspace: Path of workspace
        TempWorkspace: Path of Temp workspace
        RelWorkspace: Path of Release workspace
    '''
    Name = 'BinaryRel_{}_{}'.format(Platform, Label)
    Workspace = os.path.join(UserConfig['Workspace'], Name)
    os.mkdir(Workspace)

    TempWorkspace = os.path.join(Workspace, 'Temp')
    os.mkdir(TempWorkspace)

    RelWorkspace = os.path.join(Workspace, 'ReleaseBinaries')
    os.mkdir(RelWorkspace)
    
    return Workspace, TempWorkspace, RelWorkspace
    

def CopyFSPLicense(FspWorkspace):
    '''
    Copy FSP License files to FSP folder

    Args:
        FspWorkspace[in]: FSP Folder to copy Licenses to
    '''
    LicenseName = 'LICENSE'
    LicenseSrcPath = os.path.join(os.path.dirname(__file__), LicenseName)
    LicenseDesPath = os.path.join(FspWorkspace, LicenseName)

    shutil.copytree(LicenseSrcPath, LicenseDesPath)

def ParseArgs ():
    '''
    Parse ReleaseTool arguments
    '''
    Parser = argparse.ArgumentParser("BIOS and Fsp Binaries release")
    Parser.add_argument('Platform', help='Platform that being release')
    Parser.add_argument('Label', help='Label of release')

    return Parser.parse_args ()

def main():

    # Get User Args and configs
    Args = ParseArgs ()
    UserConfig = GetUserConfig()
    PlatConfig = GetPlatformConfig(Args.Platform)

    # Setup Workspaces
    Workspace, TempWorkspace, RelWorkspace = SetupGcRelWorkspace(UserConfig, Args.Platform, Args.Label)

    ReleaseFilesKey = 'BinRelFiles'
    GetArtifactoryFiles(PlatConfig, UserConfig, ReleaseFilesKey, Args.Label, RelWorkspace, TempWorkspace)

    # If FSP are included then include License
    FspPath = os.path.join(RelWorkspace, 'FSP')
    if os.path.exists(FspPath):
        CopyFSPLicense(FspPath)

    # Zip up binaries for release
    ArchieveName = 'BIOS and FSP Binaries for {} {}.7z'.format(Args.Platform, Args.Label)
    ArchievePath = os.path.join(Workspace, ArchieveName)
    FilesToArchive = os.path.join(RelWorkspace, '*')
    Compress7z(UserConfig['7Zip'], FilesToArchive, ArchievePath)


if __name__ == "__main__":
    main()