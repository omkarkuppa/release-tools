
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

def DownloadAndSaveFile(SaveFile, ArtFileUrl, Workspace):
    '''
    Download and save a file from Artifactory to the specified workspace.
    Args:
        SaveFile[in]: Relative path to save the file in the workspace 
        ArtFileUrl[in]: URL of the file to download
        Workspace[in]: Path to the workspace where the file will be saved
    '''
    SaveFilePath = os.path.join(Workspace, SaveFile)
    os.makedirs(os.path.dirname(SaveFilePath), exist_ok=True)
    DownloadFile(ArtFileUrl, SaveFilePath)

def DownloadAndExtractFiles(ArtFile, ArtFileUrl, Path7Zip, Workspace, TempWorkspace, Label):
    '''
    Downloads and extracts files from Artifactory to the specified workspace.
    Args:
        ArtFile[in]: Dictionary containing file information
        ArtFileUrl[in]: URL of the file to download
        Path7Zip[in]: Path to 7Zip executable
        Workspace[in]: Path to the workspace where the files will be saved
        TempWorkspace[in]: Temporary workspace to extract the zip file before copying
        Label[in]: Label to get files from 
    '''
    LabelPeriod, LabelUnderscore = GetLabelFormats(Label)

    TempFileName = os.path.basename(ArtFileUrl)
    TempFilePath = os.path.join(TempWorkspace, TempFileName)

    # Download and extract Zip
    DownloadFile(ArtFileUrl, TempFilePath)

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

def DownloadAndExtractPath(ExtractPath, ArtFileUrl, Path7Zip, Workspace, TempWorkspace):
    '''
    Downloads and extracts a directory from Artifactory to the specified workspace.
    Args:
        ExtractPath[in]: Path to extract to
        ArtFileUrl[in]: URL of the file to download
        Path7Zip[in]: Path to 7Zip executable
        Workspace[in]: Path to the workspace where the directory will be extracted
        TempWorkspace[in]: Temporary workspace to extract the zip file before copying
    '''
    TempFileName = os.path.basename(ArtFileUrl)
    TempFilePath = os.path.join(TempWorkspace, TempFileName)

    # Download and extract Zip
    DownloadFile(ArtFileUrl, TempFilePath)

    UnzipPath = os.path.join(Workspace, ExtractPath)
    Extract7z(Path7Zip, TempFilePath, UnzipPath)


def GetArtifactoryFiles(PlatConfig, UserConfig, FilesKey, Label, Workspace, TempWorkspace):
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
    LabelUrl = FindUrlBaseOffStr(PlatConfig['Artifactory']['Path'], Label)
    
    for ArtFile in PlatConfig['Artifactory'][FilesKey]:
        ArtFileDirUrl = FindUrlBaseOffStr(LabelUrl, ArtFile['FileDir'])
        ArtFileUrl = FindUrlBaseOffStr(ArtFileDirUrl, ArtFile['FileName'])
        
        if 'SaveFile' in ArtFile:
            DownloadAndSaveFile(ArtFile['SaveFile'], ArtFileUrl, Workspace)
        if 'ExtractFiles' in ArtFile:
            DownloadAndExtractFiles(ArtFile, ArtFileUrl, UserConfig['7Zip'], Workspace, TempWorkspace, Label)
        if 'ExtractPath' in ArtFile:
            DownloadAndExtractPath(ArtFile['ExtractPath'], ArtFileUrl, UserConfig['7Zip'], Workspace, TempWorkspace)
