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
import stat
import time
from subprocess import call

sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
from Common.UserConfig import *
from Common.PlatformConfig import *
import Common.Artifactory as Artifactory
import Common.GitHelper as Git
import Common.PinFile as PinHelper


class StructWorkspaces():
    Root = None         # Main Workspace for this release
    ExternSource = None # External Source Workspace to download code/git export to/upload to Staging/OTC 
    InternSource = None # Internal Source Workspace to download code
    Temp = None         # Temporary workspace to save files that only be used during this process
    Tools = None        # CE CCG Tool workspace

def SetupSrcRelWorkspace(UserConfig, Platform, Label):
    '''
    Create SRC Release Workspace and setup it up
    Args:
        UserConfig[in]: User Config settings
        Platform[in]: Platform of release
        Label[in]: Label of release
    
    Return:
        Workspace: All Workspaces paths
    '''
    Workspaces = StructWorkspaces()
    Name = 'SrcRel_{}_{}'.format(Platform, Label)

    Workspaces.Root = os.path.join(UserConfig['Workspace'], Name)
    if not os.path.exists(Workspaces.Root):
        os.mkdir(Workspaces.Root)

    Workspaces.Temp = os.path.join(Workspaces.Root, 'Temp')
    if not os.path.exists(Workspaces.Temp):
        os.mkdir(Workspaces.Temp)

    # Internal source gets created by edkrepo clone
    Workspaces.InternSource = os.path.join(Workspaces.Root, "InternSource")

    Workspaces.ExternSource = os.path.join(Workspaces.Root, "ExternSource")
    if not os.path.exists(Workspaces.ExternSource):
        os.mkdir(Workspaces.ExternSource)

    # CE Tool Directory
    Workspaces.Tools = os.path.abspath(os.path.join(os.path.dirname(__file__), os.pardir))
    print('Tool Directory: ' + Workspaces.Tools)

    return Workspaces

def GetPinManifestPath(Workspaces):
    return os.path.join(Workspaces.Root, 'PinFile.xml')
    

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

def RewordTool(ToolDirPath, LogFile, BeginCommit, EndCommit):
    '''
    Calls Reword Tool to rewrite commit messages base off Log File

    Args:
        ToolDirPath[in]: Path to Tool Directory
        LogFile[in]: Path to file with commit changes
        BeginCommit[in]: Beginning commit id 
        EndCommit[in]: End Commit id
    '''
    RewordTool =  os.path.join(ToolDirPath, 'Reword\\Reword.bat')
    Command = RewordTool
    Command += ' {}'.format(LogFile)
    Command += ' {}..{}'.format(BeginCommit, EndCommit)

    print(Command)
    RetCode = call(Command)

    return RetCode

def GetReleaseInfo(Workspaces):
    '''
    Gets Release Info from yaml file, if exists copy over template

    Args:
        Workspace[in]: All Workspace path
    Return:
        RelInfo: Release info read from yaml
    '''

    RelInfoPath = os.path.join(Workspaces.Root, 'ReleaseInfo.yaml')
    if not os.path.exists(RelInfoPath):
        RelInfoTemplate = os.path.join(Workspaces.Tools, 'SrcRelease\\ReleaseInfo_template.yaml')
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

def ArtifactoryStep(PlatConfig, UserConfig, Workspaces, Args, RelInfo):
    '''
    Get Pin Manifest file from artifactory

    Args:
        PlatConfig[in]: Platform configuration
        UserConfig[in]: User Configuration
        Workspaces[in]: All Workspaces
        Args[in]: Tool Arguments
        RelInfo[in/out]: Release Information 
    
    Return:
        Status: True if completed step otherwise False
    '''
    FilesKey = 'SrcRelFiles'
    Artifactory.GetArtifactoryFiles(PlatConfig, UserConfig, FilesKey, Args.Label, Workspaces.Root, Workspaces.Temp)
    
    return True

def GitInternalRepoStep(PlatConfig, UserConfig, Workspaces, Args, RelInfo):
    '''
    Get Source Repo(Internal repos)

    Args:
        PlatConfig[in]: Platform configuration
        UserConfig[in]: User Configuration
        Workspaces[in]: All Workspaces
        Args[in]: Tool Arguments
        RelInfo[in/out]: Release Information 
    
    Return:
        Status: True if completed step otherwise False
    '''
    # Read Pinfile to get project name
    PinFilePath = GetPinManifestPath(Workspaces)
    ProjectName = PinHelper.GetEdkRepoProject(PinFilePath)
    print('Edkrepo ProjectName' + ProjectName)

    # Get Source Repo(Internal repos)
    if os.path.exists(Workspaces.InternSource):
        shutil.rmtree(Workspaces.InternSource)
    RetCode = Git.EdkRepoClone(ProjectName, Workspaces.InternSource)

    return (RetCode == 0)


def RemoveReadOnly(Func, Path, _):
    """
    Error handler for `shutil.rmtree`.

    If the removal fails, it changes the file to be writable and then retries.
    """
    os.chmod(Path, stat.S_IWRITE)
    Func(Path)

def GitExternalRepoStep(PlatConfig, UserConfig, Workspaces, Args, RelInfo):
    '''
    Get External Source Repos

    Args:
        PlatConfig[in]: Platform configuration
        UserConfig[in]: User Configuration
        Workspaces[in]: All Workspaces
        Args[in]: Tool Arguments
        RelInfo[in/out]: Release Information 
    
    Return:
        Status: True if completed step otherwise False
    '''
    for Repo in PlatConfig['CERepos']:
        RepoPath = os.path.join(Workspaces.ExternSource, Repo['Name'])

        # Check if Repo has successful been downloaded already
        if Repo['Name'] in RelInfo['Steps']['GitExternalRepo']['Repo']:
            if RelInfo['Steps']['GitExternalRepo']['Repo'][Repo['Name']] == True:
                continue
            else:
                # Failed before removed folders to have a clean git clone
                if os.path.exists(RepoPath):
                        shutil.rmtree(RepoPath, onerror=remove_readonly)
                        
                        # Wait until the directory is removed
                        while os.path.exists(RepoPath):
                            time.sleep(0.1)
                        
        
        RetCode = Git.GitClone(Repo['Staging'], RepoPath)
        
        # Ensure 'Repo' is a dictionary
        if not isinstance(RelInfo['Steps']['GitExternalRepo'].get('Repo'), dict):
            RelInfo['Steps']['GitExternalRepo']['Repo'] = {}
        
        RelInfo['Steps']['GitExternalRepo']['Repo'][Repo['Name']] = (RetCode == 0)
        if (RetCode == 0) != True:
            break

    return (RetCode == 0)

def GitExportStep(PlatConfig, UserConfig, Workspaces, Args, RelInfo):
    '''
    Git export code from internal source to external source
    
    Args:
        PlatConfig[in]: Platform configuration
        UserConfig[in]: User Configuration
        Workspaces[in]: All Workspaces
        Args[in]: Tool Arguments
        RelInfo[in/out]: Release Information 
    
    Return:
        Status: True if completed step otherwise False
    '''
    # Need to change to git directory to run it
    SaveCurrentDir = os.getcwd()
    GitExportDir = os.path.join(UserConfig['CrTools'], 'xpg-tools\\GitExport')
    os.chdir(GitExportDir)
    print('GitExport CWD: ' + os.getcwd())
    PinFilePath = GetPinManifestPath(Workspaces)

    for Repo in PlatConfig['CERepos']:
        # Check if Repo has successful been Git Exported already
        if Repo['Name'] in RelInfo['Steps']['GitExport']['Repo']:
            if RelInfo['Steps']['GitExport']['Repo'][Repo['Name']] == True:
                continue
    
        # Ensure 'Repo' is a dictionary from yaml file
        if not isinstance(RelInfo['Steps']['GitExport'].get('Repo'), dict):
            RelInfo['Steps']['GitExport']['Repo'] = {}
        
        # Check if Repo path exists
        ExternRepoPath = os.path.join(Workspaces.ExternSource, Repo['Name'])
        ExternRepoExists = os.path.exists(ExternRepoPath)
        InternRepoPath = os.path.join(Workspaces.InternSource, Repo['Name'])
        InternRepoExists = os.path.exists(InternRepoPath)

        if not ExternRepoExists or not InternRepoExists:
            print('Error: Repo does not exist: {}'.format(Repo['Name']))
            RelInfo['Steps']['GitExport']['Repo'][Repo['Name']] = False
            continue

        ExternBaseCommit, InternBaseCommit = Git.GetLastCommitIds(ExternRepoPath)
        IntenTargetBranch, InternTargetCommit = PinHelper.GetTargetInfo(PinFilePath, Repo['Name'])
        RepoInfo = {}
        RepoInfo['Name'] = Repo['Name']
        RepoInfo['Internal'] = {}
        RepoInfo['External'] = {}
        RepoInfo['Internal']['TargetCommit'] = InternTargetCommit
        RepoInfo['Internal']['BaseCommit'] = InternBaseCommit
        RepoInfo['External']['BaseCommit'] = ExternBaseCommit
        
        RetCode = Git.GitExport(Workspaces.InternSource, Workspaces.ExternSource, Repo['Name'], InternBaseCommit, InternTargetCommit, Repo['GitExportIni'])

        RelInfo['Steps']['GitExport']['Repo'][Repo['Name']] = (RetCode == 0)
        if (RetCode == 0) != True:
            break

        ExternTargetCommit, InternTargetCommit = Git.GetLastCommitIds(ExternRepoPath)

        RepoInfo['External']['TargetCommit'] = ExternTargetCommit
        RelInfo['Repo'].append(RepoInfo)

    Status =  True
    for Repo in PlatConfig['CERepos']:
        if Repo['Name'] in RelInfo['Steps']['GitExport']['Repo']:
            Status &= RelInfo['Steps']['GitExport']['Repo'][Repo['Name']]
        else:
            Status = False

    return Status

def FetchLogStep(PlatConfig, UserConfig, Workspaces, Args, RelInfo):
    '''
    Runs the FetchLog Tool which gets the commit messages between 
    to labels/commits id and saves them to a log file
    
    Args:
        PlatConfig[in]: Platform configuration
        UserConfig[in]: User Configuration
        Workspaces[in]: All Workspaces
        Args[in]: Tool Arguments
        RelInfo[in/out]: Release Information 
    
    Return:
        Status: True if completed step otherwise False
    '''

    for Repo in PlatConfig['CERepos']:
        if Repo['FetchLog'] == False:
            continue

        RepoInfo = None
        for Info in RelInfo['Repo']:
            if Info['Name'] == Repo['Name']:
                RepoInfo = Info

        RepoPath = os.path.join(Workspaces.ExternSource, Repo['Name'])
        os.chdir(RepoPath)
        print('Changed to directory: ', os.getcwd())

        # ? Update to use repo name if we ever need to do checks for multiple repos?
        FetchLog = os.path.join(Workspaces.Root, 'Staging.log')
        FetchCommitLog(Workspaces.Tools, RepoInfo['External']['BaseCommit'], RepoInfo['External']['TargetCommit'], FetchLog)

    return True

def BackstopStep(PlatConfig, UserConfig, Workspaces, Args, RelInfo):
    '''
    Run BackStop tool which flags keywords found in fetch log and saves report

    Args:
        PlatConfig[in]: Platform configuration
        UserConfig[in]: User Configuration
        Workspaces[in]: All Workspaces
        Args[in]: Tool Arguments
        RelInfo[in/out]: Release Information 
    
    Return:
        Status: True if completed step otherwise False
    '''
    # ? Update to use repo name if we ever need to do checks for multiple repos?
    FetchLog = os.path.join(Workspaces.Root, 'Staging.log')
    BackstopOutput = os.path.join(Workspaces.Root, 'ReportText.txt')
    BackStopLog (Workspaces.Tools, FetchLog, PlatConfig['ProjectName'], BackstopOutput)

    return True

def RewordStep(PlatConfig, UserConfig, Workspaces, Args, RelInfo):
    '''
    Run Reword tool which rewrites commit message base off Staging.log

    Args:
        PlatConfig[in]: Platform configuration
        UserConfig[in]: User Configuration
        Workspaces[in]: All Workspaces
        Args[in]: Tool Arguments
        RelInfo[in/out]: Release Information 
    
    Return:
        Status: True if completed step otherwise False
    '''
    FetchLog = os.path.join(Workspaces.Root, 'Staging.log')

    for Repo in PlatConfig['CERepos']:
        if Repo['FetchLog'] == False:
            continue

        RepoInfo = None
        for Info in RelInfo['Repo']:
            if Info['Name'] == Repo['Name']:
                RepoInfo = Info

        RepoPath = os.path.join(Workspaces.ExternSource, Repo['Name'])
        os.chdir(RepoPath)
        print('Changed to directory: ', os.getcwd())

        # ? Update to use repo name if we ever need to do checks for multiple repos?
        FetchLog = os.path.join(Workspaces.Root, 'Staging.log')
        
        RewordTool(Workspaces.Tools, FetchLog, RepoInfo['External']['BaseCommit'], RepoInfo['External']['TargetCommit'])

def StagingStep(PlatConfig, UserConfig, Workspaces, Args, RelInfo):
    '''
    Args:
        PlatConfig[in]: Platform configuration
        UserConfig[in]: User Configuration
        Workspaces[in]: All Workspaces
        Args[in]: Tool Arguments
        RelInfo[in/out]: Release Information 

    Return:
        Status: True if completed step otherwise False
    '''
    for Repo in PlatConfig['CERepos']:
        RepoPath = os.path.join(Workspaces.ExternSource, Repo['Name'])

        # Check if Repo has already been pushed to staging
        if Repo['Name'] in RelInfo['Steps']['Staging']['Repo']:
            if RelInfo['Steps']['Staging']['Repo'][Repo['Name']] == True:
                continue
                        
        
        RetCode = Git.GitPush(RepoPath, Repo['Staging'], None, True, True)
        
        # Ensure 'Repo' is a dictionary
        if not isinstance(RelInfo['Steps']['Staging'].get('Repo'), dict):
            RelInfo['Steps']['Staging']['Repo'] = {}
        
        RelInfo['Steps']['Staging']['Repo'][Repo['Name']] = (RetCode == 0)
        if (RetCode == 0) != True:
            break

    return (RetCode == 0)
    
    
def OtcShareStep(PlatConfig, UserConfig, Workspaces, Args, RelInfo):
    '''
    Args:
        PlatConfig[in]: Platform configuration
        UserConfig[in]: User Configuration
        Workspaces[in]: All Workspaces
        Args[in]: Tool Arguments
        RelInfo[in/out]: Release Information 

    Return:
        Status: True if completed step otherwise False
    '''
    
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

    # Setup Workspaces
    Workspaces = SetupSrcRelWorkspace(UserConfig, Args.Platform, Args.Label)

    RelInfo = GetReleaseInfo(Workspaces)

    # Source Release Steps Dictonary
    # 'NameOfStep': FunctionToCall
    #  All Functions must have same Arguments/returns
    StepsDict = {
        'Artifactory': ArtifactoryStep,
        'GitInternalRepo': GitInternalRepoStep,
        'GitExternalRepo': GitExternalRepoStep,
        'GitExport': GitExportStep,
        'FetchLog': FetchLogStep,
        'Backstop': BackstopStep
    }

    LastSteps = {
        'Reword': RewordStep,
        #ToDo: should there be a pre-staging right after git export/backstop for sending to team
        'Staging': StagingStep,
        'OtcShare': OtcShareStep
    }

    for StepName in StepsDict:
        if RelInfo['Steps'][StepName]['Status'] != True:
            print('Running Step: ' + StepName)
            Status = StepsDict[StepName](PlatConfig, UserConfig, Workspaces, Args, RelInfo)
            RelInfo['Steps'][StepName]['Status'] = Status
            UpdateReleaseInfo(Workspaces.Root, RelInfo)

            if Status != True:
                # stop if a step fails
                print('Failed on Step: ' + StepName)
                break
            else:
                print('Finished Step: ' + StepName)


    
if __name__ == "__main__":
    main()