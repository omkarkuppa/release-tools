import sys
import os
import xml.etree.ElementTree as ET

def GetEdkRepoProject(PinPath):
    '''
    Get Project name for Edkrepo tool
    
    Args:
        PinPath[in]: Path to pin file
    '''
    root = ET.parse(PinPath)
    ProjectName = root.find('.//ProjectInfo//CodeName')
    return ProjectName.text

def GetTargetInfo(PinPath, Repo):
    '''
    Get Target Commit Id from Pin File

    Args:
        PinPath[in]: Path to Pin file
        Repo[in]: Name of repo
    
    Returns:
        Branch[in]: Branch used
        Commit[in]: Target Commit Id
    '''
    root = ET.parse(PinPath)

    Commit = None
    Branch = None
    for Source in root.findall('.//Combination/Source'):
        if Source.attrib['localRoot'] == Repo:
            Commit = Source.attrib['commit']
            Branch = Source.attrib['branch']
            break
    
    return Branch, Commit