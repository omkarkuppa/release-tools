
import shutil
import sys
import os
from pathlib import Path


sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
from Common.Download import *
from Common.ZipHelper import *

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
    LabelUnderscore = Label.replace('.','_')
    LabelPeriod = Label.replace('_','.')

    for ArtFile in PlatConfig['Artifactory'][FilesKey]:
        ArtFileDirUrl = FindUrlBaseOffStr(LabelUrl, ArtFile['FileDir'])
        ArtFileUrl = FindUrlBaseOffStr(ArtFileDirUrl, ArtFile['FileName'])
        
        if 'SaveFile' in ArtFile:
            #
            # Download and save file to release folder
            #
            SaveFilePath = os.path.join(Workspace, ArtFile['SaveFile'])

            os.makedirs(os.path.dirname(SaveFilePath), exist_ok=True)
            DownloadFile(ArtFileUrl, SaveFilePath)

        if 'ExtractFiles' in ArtFile:
            #
            # Downloads and extract file to temp folder, then copy specific files
            # to the release folder
            #
            TempFileName = os.path.basename(ArtFileUrl)
            TempFilePath = os.path.join(TempWorkspace, TempFileName)

            # Download and extract Zip
            DownloadFile(ArtFileUrl, TempFilePath)

            ZipWorkspace = os.path.join(TempWorkspace, Path(TempFilePath).stem)
            Extract7z(UserConfig['7Zip'], TempFilePath, ZipWorkspace)

            for ExtractFile in ArtFile['ExtractFiles']:
                # Copy Files to release folder from Extracted zip file 
                
                # Yaml names can be dynamic and will format with variable values
                ZipFileName = ExtractFile['ZipFile'].format(LabelPeriod = LabelPeriod, LabelUnderscore = LabelUnderscore)
                ZipFilePath = os.path.join(ZipWorkspace, ZipFileName)
                SaveFileName = ExtractFile['SaveFile'].format(LabelPeriod = LabelPeriod, LabelUnderscore = LabelUnderscore)
                SaveFilePath = os.path.join(Workspace, SaveFileName)

                os.makedirs(os.path.dirname(SaveFilePath), exist_ok=True)
                shutil.copy(ZipFilePath, SaveFilePath)

        if 'ExtractPath' in ArtFile:
            #
            # Downloads and extract directory to specific folder
            #
            TempFileName = os.path.basename(ArtFileUrl)
            TempFilePath = os.path.join(TempWorkspace, TempFileName)

            # Download and extract Zip
            DownloadFile(ArtFileUrl, TempFilePath)

            UnzipPath = os.path.join(Workspace, ArtFile['ExtractPath'])
            Extract7z(UserConfig['7Zip'], TempFilePath, UnzipPath)
