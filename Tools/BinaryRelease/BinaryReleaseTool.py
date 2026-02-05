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
import getpass
import logging
from pathlib import Path

sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
from Common.UserConfig import *
from Common.PlatformConfig import *
from Common.Artifactory import *
from Common.ZipHelper import *
import Common.Logger as LoggerHelper

# Create Logger
Logger = logging.getLogger(__name__)

class StructWorkspaces():
    Root = None         # Main Workspace for this release
    Release = None      # Release Binaries workspace
    Build = None        # Building Workspace
    Temp = None         # Temporary workspace to save files that only be used during this process

def SetupGcRelWorkspace(UserConfig, Platform, Label):
    '''
    Create GC Binaries Release Workspace and setup it up
    Args:
        UserConfig[in]: User Config settings
        Platform[in]: Platform of release
        Label[in]: Label of release
    
    Return:
        Workspace: All Workspaces paths
    '''
    Workspaces = StructWorkspaces()
    Name = 'BinaryRel_{}_{}'.format(Platform, Label)

    Workspaces.Root = os.path.join(UserConfig['Workspace'], Name)
    os.mkdir(Workspaces.Root)

    Workspaces.Temp = os.path.join(Workspaces.Root, 'Temp')
    os.mkdir(Workspaces.Temp)

    Workspaces.Release = os.path.join(Workspaces.Root, 'ReleaseBinaries')
    os.mkdir(Workspaces.Release)

    Workspaces.Build = os.path.join(Workspaces.Root, 'TestBld')
    os.mkdir(Workspaces.Build)

    return Workspaces
    

def CopyFSPLicense(FspWorkspace):
    '''
    Copy FSP License files to FSP folder

    Args:
        FspWorkspace[in]: FSP Folder to copy Licenses to
    '''
    LicenseName = 'LICENSE'
    LicenseFsp = 'FSP'
    LicenseSrcPath = os.path.join(os.path.dirname(__file__), LicenseName, LicenseFsp)
    LicenseDesPath = os.path.join(FspWorkspace, LicenseName)

    shutil.copytree(LicenseSrcPath, LicenseDesPath, dirs_exist_ok=True)

def CopyBIOSLicense(BiosWorkspace):
    '''
    Copy BIOS License files to BIOS Folder
    
    Args:
        BiosWorkspace[in]: BIOs folder to copy Lincense to 
    '''
    LicenseName = 'LICENSE'
    LicenseBios = 'BIOS'
    LicenseSrcPath = os.path.join(os.path.dirname(__file__), LicenseName, LicenseBios)

    shutil.copytree(LicenseSrcPath, BiosWorkspace, dirs_exist_ok=True)


def BuildFspWBios(PlatConfig, BuildWorkspace):
    '''
    Build BIOS

    Args:
        PlatConfig[in]: Platform configuration
        BuildWorkspace[in]: Build Workspace
    Return:
        RetCode: Return code
    '''
    BuildDir = os.path.join(BuildWorkspace, PlatConfig['Build']['Directory'])
    os.chdir(BuildDir)
    Command = PlatConfig['Build']['FspWCommand']

    RetCode = call(Command)

    return RetCode

def ParseArgs ():
    '''
    Parse ReleaseTool arguments
    '''
    Parser = argparse.ArgumentParser("BIOS and Fsp Binaries release")
    Parser.add_argument('Platform', help='Platform that being release')
    Parser.add_argument('Label', help='Label of release')
    Parser.add_argument ("-fspw", "--Fspwrapper", help="Provide label to use as base for fspwrapper build that uses this label release", default=None)
    Parser.add_argument('-v', '--verbose', action='store_true', help='Verbose output')

    return Parser.parse_args ()

def main():
    Password = None
    # Get User Args and configs
    Args = ParseArgs ()
    UserConfig = GetUserConfig()
    PlatConfig = GetPlatformConfig(Args.Platform)

    # Setup Workspaces
    Workspaces = SetupGcRelWorkspace(UserConfig, Args.Platform, Args.Label)
    
    # Setup logging with workspace path
    LogLevel = logging.INFO
    if Args.verbose:
        LogLevel = logging.DEBUG
    LoggerHelper.SetupLogging(Workspaces.Root, LogLevel)
    Logger.info(f"Starting Binary Release Tool for Platform: {Args.Platform}, Label: {Args.Label}")
    Logger.info(f"Command line arguments: {sys.argv}")
    if 'Auth' in PlatConfig['Artifactory'] and PlatConfig['Artifactory']['Auth']:
        Password = getpass.getpass("Enter Artifactory Password for {}: ".format(UserConfig['UserName']))
    ReleaseFilesKey = 'BinRelFiles'
    GetArtifactoryFiles(PlatConfig, UserConfig, ReleaseFilesKey, Args.Label, Workspaces.Release, Workspaces.Temp, Password)

    # If FSP are included then include License
    FspPath = os.path.join(Workspaces.Release, 'FSP')
    if os.path.exists(FspPath):
        CopyFSPLicense(FspPath)
    
    BiosPath = os.path.join(Workspaces.Release, 'BIOS')
    if os.path.exists(BiosPath):
        CopyBIOSLicense(BiosPath)

    # Zip up binaries for release
    ArchieveName = 'BIOS and FSP Binaries for {} {}.7z'.format(Args.Platform, Args.Label)
    ArchievePath = os.path.join(Workspaces.Root, ArchieveName)
    FilesToArchive = os.path.join(Workspaces.Release, '*')
    Compress7z(UserConfig['7Zip'], FilesToArchive, ArchievePath)

    if Args.Fspwrapper != None:
        # Download build files
        BuildFilesKey = 'BuildFiles'
        GetArtifactoryFiles(PlatConfig, UserConfig, BuildFilesKey, Args.Fspwrapper, Workspaces.Build, Workspaces.Temp, Password)
        FspPath = None
        # copy fsp bins from current label
        for Binaries in PlatConfig['Artifactory']['BinRelFiles']:
            if 'FspBldPath' in Binaries:
                FspPath = os.path.join(Workspaces.Release, Binaries['SaveFile'])
                FspExtractPath = os.path.join(Workspaces.Build, Binaries['FspBldPath'])
                break
        if FspPath != None:
            Extract7z(UserConfig['7Zip'], FspPath, FspExtractPath)
            BuildFspWBios(PlatConfig, Workspaces.Build)


if __name__ == "__main__":
    main()