'''
Source Release Tool
This tool gets internal source and prepares it for release.

Args:
    Platform: Platform that being release
    Label: Label to release

Ex.
    GNRWS:
    py BinaryReleaseTool.py GNRWS 30.D.59
'''
import sys
import os
import argparse
import shutil
from subprocess import call

sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
from Common.UserConfig import *
from Common.PlatformConfig import *
import Common.Artifactory as Artifactory
import Common.GitHelper as Git
import Common.PinFile as PinHelper

def SetupSrcRelWorkspace(UserConfig, Platform, Label):
    '''
    Create SRC Release Workspace and setup it up
    Args:
        UserConfig[in]: User Config settings
        Platform[in]: Platform of release
        Label[in]: Label of release
    
    Return:
        Workspace: Path of workspace
        TempWorkspace: Path of Temp workspace
    '''
    Name = 'SrcRel_{}_{}'.format(Platform, Label)
    Workspace = os.path.join(UserConfig['Workspace'], Name)
    if not os.path.exists(Workspace):
        os.mkdir(Workspace)

    TempWorkspace = os.path.join(Workspace, 'Temp')
    if not os.path.exists(TempWorkspace):
        os.mkdir(TempWorkspace)

    InternSourceWorkspace = os.path.join(Workspace, "InternSource")

    ExternSourceWorkspace = os.path.join(Workspace, "ExternSource")
    if not os.path.exists(ExternSourceWorkspace):
        os.mkdir(ExternSourceWorkspace)

    return Workspace, TempWorkspace, InternSourceWorkspace, ExternSourceWorkspace

def FetchCommitLog(ToolDirPath, BeginCommit, EndCommit, OutputFilePath):
    '''
    Calls Fetch tool to log commit messages from range of two commits

    Args:
        ToolDirPath[in]: Path to Tool Directory
        BeginCommit[in]: Beginning commit id 
        EndCommit[in]: End Commit id
        OutputFilePath[in]: Output File Path
    Return:
        RetCode: Return code from Fetch Tool
    '''
    Command = os.path.join(ToolDirPath, 'FetchLog\\fetch_log.bat')
    Command += ' {}..{}'.format(BeginCommit, EndCommit)
    Command += ' > {}'.format(OutputFilePath)

    print(Command)
    RetCode = call(Command)

    return RetCode

def BackStopLog(ToolDirPath, LogFile, ProjectName, OutputFile = None):
    '''
    Calls Back Stop Tool to flag keywords from commit messages to look into
    
    Args:
        ToolDirPath[in]: Path to Tool Directory
        LogFile[in]: Path to file to search for keywords
        ProjectName[in]: Project Name
        OutputFile[in]: Path to output file
    
    Return:
        RetCode: Return code from BackStop Tool
    '''
    BackStopTool = os.path.join(ToolDirPath, 'BackStop\\BackStopTool.py')
    Command =  'py {}'.format(BackStopTool)
    Command += ' {}'.format(LogFile)
    Command += ' {}'.format(ProjectName)
    if OutputFile != None:
        Command += ' -o {}'.format(OutputFile)

    print(Command)
    RetCode = call(Command)

    return RetCode

def GetReleaseInfo(ToolDirPath, Workspace):
    '''
    Gets Release Info from yaml file, if exists copy over template

    Args:
        ToolDirPath[in]: Tool Directory Path
        Workspace[in]: Workspace path
    Return:
        RelInfo: Release info read from yaml
    '''

    RelInfoPath = os.path.join(Workspace, 'ReleaseInfo.yaml')
    if not os.path.exists(RelInfoPath):
        RelInfoTemplate = os.path.join(ToolDirPath, 'SrcReleaseTool\\ReleaseInfo_template.yaml')
        shutil.copy(RelInfoTemplate, RelInfoPath)

    with open(RelInfoPath, 'r') as File:
        RelInfo = yaml.safe_load(File)
    
    return RelInfo

def UpdateReleaseInfo(Workspace, RelInfo):
    '''
    Write release info to yaml file
    
    Args:
        Workspace[in]: Workspace path
        RelInfo[in]: Release info to write to yaml file
    '''
    RelInfoPath = os.path.join(Workspace, 'ReleaseInfo.yaml')

    with open(RelInfoPath, 'w') as File:
        yaml.dump(RelInfo, File, sort_keys=False)
    
def ParseArgs():
    '''
    Parse ReleaseTool arguments
    '''
    print(sys.argv)
    Parser = argparse.ArgumentParser("Release reference code")
    Parser.add_argument('Platform', help='Platform that being release')
    Parser.add_argument('Label', help='Label of release')

    return Parser.parse_args ()

def main():
    # Get User Args and configs
    Args = ParseArgs()
    UserConfig = GetUserConfig()
    PlatConfig = GetPlatformConfig(Args.Platform)

    ToolDirPath = os.path.abspath(os.path.dirname(os.path.dirname(__file__)))
    print('Tool Directory: ' + ToolDirPath)
    # Setup Workspaces
    Workspace, TempWorkspace, InternSourceWorkspace, ExternSourceWorkspace = SetupSrcRelWorkspace(UserConfig, Args.Platform, Args.Label)

    RelInfo = GetReleaseInfo(ToolDirPath, Workspace)
    
    # 1. Get Pin Manifest
    if RelInfo['Steps']['Artifactory']['Status'] != True:
        FilesKey = 'SrcRelFiles'
        Artifactory.GetArtifactoryFiles(PlatConfig, UserConfig, FilesKey, Args.Label, Workspace, TempWorkspace)
        
        # Keep Track of Release process
        RelInfo['Steps']['Artifactory']['Status']  = True
        UpdateReleaseInfo(Workspace, RelInfo)
    
    PinFilePath = os.path.join(Workspace, 'PinFile.xml')
    ProjectName = PinHelper.GetEdkRepoProject(PinFilePath)
    print('Edkrepo ProjectName' + ProjectName)

    # 2. Get Source Repo(Internal repos)
    if RelInfo['Steps']['GitInternalRepo']['Status']  != True:
        if os.path.exists(InternSourceWorkspace):
            shutil.rmtree(InternSourceWorkspace)
        RetCode = Git.EdkRepoClone(ProjectName, InternSourceWorkspace)
        RelInfo['Steps']['GitInternalRepo']['Status'] = (RetCode == 0)
        UpdateReleaseInfo(Workspace, RelInfo)

    # 3. Get Target Repo(Staging repos)
    if RelInfo['Steps']['GitExternalRepo']['Status'] != True:
        for Repo in PlatConfig['CERepos']:
            RepoPath = os.path.join(ExternSourceWorkspace, Repo['Name'])
            RetCode = Git.GitClone(Repo['Staging'], RepoPath)
        # ToDo: add status per repo
        RelInfo['Steps']['GitExternalRepo']['Status'] = True
        UpdateReleaseInfo(Workspace, RelInfo)

    # 4. Run Gitexport
    # Need to change to git directory to run it
    if RelInfo['Steps']['GitExport']['Status'] != True:
        SaveCurrentDir = os.getcwd()
        GitExportDir = os.path.join(UserConfig['CrTools'], 'xpg-tools\\GitExport')
        os.chdir(GitExportDir)
        print('current CWD: ' + os.getcwd())
        for Repo in PlatConfig['CERepos']:
            ExternRepoPath = os.path.join(ExternSourceWorkspace, Repo['Name'])
            ExternBaseCommit, InternBaseCommit = Git.GetLastCommitIds(ExternRepoPath)
            IntenTargetBranch, InternTargetCommit = PinHelper.GetTargetInfo(PinFilePath, Repo['Name'])
            
            RepoInfo = {}
            RepoInfo['Name'] = Repo['Name']
            RepoInfo['Internal'] = {}
            RepoInfo['External'] = {}
            RepoInfo['Internal']['TargetCommit'] = InternTargetCommit
            RepoInfo['Internal']['BaseCommit'] = InternBaseCommit
            RepoInfo['External']['BaseCommit'] = ExternBaseCommit
            
            Git.GitExport(InternSourceWorkspace, ExternSourceWorkspace, Repo['Name'], InternBaseCommit, InternTargetCommit, Repo['GitExportIni'])
            ExternTargetCommit, InternTargetCommit = Git.GetLastCommitIds(ExternRepoPath)

            RepoInfo['External']['TargetCommit'] = ExternTargetCommit
            RelInfo['Repo'].append(RepoInfo)

        RelInfo['Steps']['GitExport']['Status'] = True
        UpdateReleaseInfo(Workspace, RelInfo)
    
    # 5. Run fetch log
    if RelInfo['Steps']['FetchLog']['Status'] != True:
        for Repo in PlatConfig['CERepos']:
            if Repo['FetchLog'] == False:
                continue

            RepoInfo = None
            for Info in RelInfo['Repo']:
                if Info['Name'] == Repo['Name']:
                    RepoInfo = Info

            RepoPath = os.path.join(ExternSourceWorkspace, Repo['Name'])
            os.chdir(RepoPath)
            print('Changed to directory: ', os.getcwd())

            # ? Update to use repo name if we ever need to do checks for multiple repos?
            FetchLog = os.path.join(Workspace, 'Staging.log')
            FetchCommitLog(ToolDirPath, RepoInfo['External']['BaseCommit'], RepoInfo['External']['TargetCommit'], FetchLog)
        RelInfo['Steps']['FetchLog']['Status'] = True
        UpdateReleaseInfo(Workspace, RelInfo)
    
    # 6. Run backstop
    if RelInfo['Steps']['Backstop']['Status'] != True:
        # ? Update to use repo name if we ever need to do checks for multiple repos?
        FetchLog = os.path.join(Workspace, 'Staging.log')
        BackstopOutput = os.path.join(Workspace, 'ReportText.txt')
        BackStopLog (ToolDirPath, FetchLog, PlatConfig['ProjectName'], BackstopOutput)
        RelInfo['Steps']['Backstop']['Status'] = True
        UpdateReleaseInfo(Workspace, RelInfo)


    
if __name__ == "__main__":
    main()