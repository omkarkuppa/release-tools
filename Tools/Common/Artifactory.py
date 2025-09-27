
import shutil
import sys
import os
from pathlib import Path


sys.path.append(os.path.join(os.path.dirname(__file__), '../..'))
from Tools.Common.Download import *
from Tools.Common.ZipHelper import *

def GetLabelFormats(Label):
    '''
    Get label formats for the given label.
    
    Args:
        Label[in]: Label to format
    Returns:
        LabelPeriod: Label with periods for formatting
        LabelUnderscore: Label with underscores for formatting
    '''
    LabelPeriod = Label.replace('_','.')
    LabelUnderscore = Label.replace('.','_')
    return LabelPeriod, LabelUnderscore

def DownloadAndSaveFile(SaveFile, ArtFileUrl, Workspace, UserName=None, Password=None):
    '''
    Download and save a file from Artifactory to the specified workspace.
    Args:
        SaveFile[in]: Relative path to save the file in the workspace 
        ArtFileUrl[in]: URL of the file to download
        Workspace[in]: Path to the workspace where the file will be saved
        UserName[in]: Optional username for authentication
        Password[in]: Optional password for authentication
    '''
    SaveFilePath = os.path.join(Workspace, SaveFile)
    os.makedirs(os.path.dirname(SaveFilePath), exist_ok=True)
    DownloadFile(ArtFileUrl, SaveFilePath, UserName, Password)

def DownloadAndExtractFiles(ArtFile, ArtFileUrl, Path7Zip, Workspace, TempWorkspace, Label, UserName=None, Password=None):
    '''
    Downloads and extracts files from Artifactory to the specified workspace.
    Args:
        ArtFile[in]: Dictionary containing file information
        ArtFileUrl[in]: URL of the file to download
        Path7Zip[in]: Path to 7Zip executable
        Workspace[in]: Path to the workspace where the files will be saved
        TempWorkspace[in]: Temporary workspace to extract the zip file before copying
        Label[in]: Label to get files from 
        UserName[in]: Optional username for authentication
        Password[in]: Optional password for authentication
    '''
    LabelPeriod, LabelUnderscore = GetLabelFormats(Label)

    TempFileName = os.path.basename(ArtFileUrl)
    TempFilePath = os.path.join(TempWorkspace, TempFileName)

    # Download and extract Zip
    DownloadFile(ArtFileUrl, TempFilePath, UserName, Password)

    ZipWorkspace = os.path.join(TempWorkspace, Path(TempFilePath).stem)
    Extract7z(Path7Zip, TempFilePath, ZipWorkspace)

    for ExtractFile in ArtFile['ExtractFiles']:
        # Copy Files to release folder from Extracted zip file 

        # Yaml names can be dynamic and will format with variable values
        ZipFileName = ExtractFile['ZipFile'].format(LabelPeriod=LabelPeriod, LabelUnderscore=LabelUnderscore)
        ZipFilePath = os.path.join(ZipWorkspace, ZipFileName)
        SaveFileName = ExtractFile['SaveFile'].format(LabelPeriod=LabelPeriod, LabelUnderscore=LabelUnderscore)
        SaveFilePath = os.path.join(Workspace, SaveFileName)

        os.makedirs(os.path.dirname(SaveFilePath), exist_ok=True)
        shutil.copy(ZipFilePath, SaveFilePath)

def DownloadAndExtractPath(ExtractPath, ArtFileUrl, Path7Zip, Workspace, TempWorkspace, UserName=None, Password=None):
    '''
    Downloads and extracts a directory from Artifactory to the specified workspace.
    Args:
        ExtractPath[in]: Path to extract to
        ArtFileUrl[in]: URL of the file to download
        Path7Zip[in]: Path to 7Zip executable
        Workspace[in]: Path to the workspace where the directory will be extracted
        TempWorkspace[in]: Temporary workspace to extract the zip file before copying
        UserName[in]: Optional username for authentication
        Password[in]: Optional password for authentication
    '''
    TempFileName = os.path.basename(ArtFileUrl)
    TempFilePath = os.path.join(TempWorkspace, TempFileName)

    # Download and extract Zip
    DownloadFile(ArtFileUrl, TempFilePath, UserName, Password)

    UnzipPath = os.path.join(Workspace, ExtractPath)
    Extract7z(Path7Zip, TempFilePath, UnzipPath)


def GetArtifactoryFiles(PlatConfig, UserConfig, FilesKey, Label, Workspace, TempWorkspace, Password=None):
    '''
    Get Artifactory files to workspace

    Args:
        PlatformConfig[in]: Platform configuration
        UserConfig[in]: User configuration
        FilesKey[in]: Yaml Key for Files to download and save
        Label[in]: Label to get files from
        Workspace[in]: Workspace to save files to
        TempWorkspace[in]: Tempory Workspace to extract zip to save files
    '''
    if 'Auth' in PlatConfig['Artifactory'] and PlatConfig['Artifactory']['Auth']:
        if Password is None:
            raise ValueError("Password must be provided if Artifactory authentication is enabled.")
        elif 'UserName' not in UserConfig:
            raise ValueError("UserConfig must contain 'UserName' if Artifactory authentication is enabled.")
        elif UserConfig['UserName'] is None or UserConfig['UserName'] == '':
            raise ValueError("UserConfig 'UserName' cannot be empty if Artifactory authentication is enabled.")
        UserName = UserConfig['UserName']
    else:
        UserName = None
        Password = None

    LabelUrl = FindUrlBaseOffStr(PlatConfig['Artifactory']['Path'], Label, UserName, Password)

    for ArtFile in PlatConfig['Artifactory'][FilesKey]:
        ArtFileDirUrl = FindUrlBaseOffStr(LabelUrl, ArtFile['FileDir'], UserName, Password)
        ArtFileUrl = FindUrlBaseOffStr(ArtFileDirUrl, ArtFile['FileName'], UserName, Password)

        if 'SaveFile' in ArtFile:
            DownloadAndSaveFile(ArtFile['SaveFile'], ArtFileUrl, Workspace, UserName, Password)
        if 'ExtractFiles' in ArtFile:
            DownloadAndExtractFiles(ArtFile, ArtFileUrl, UserConfig['7Zip'], Workspace, TempWorkspace, Label, UserName, Password)
        if 'ExtractPath' in ArtFile:
            DownloadAndExtractPath(ArtFile['ExtractPath'], ArtFileUrl, UserConfig['7Zip'], Workspace, TempWorkspace, UserName, Password)
