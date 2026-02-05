import sys
import os
import git
from rich import console, progress
from subprocess import call
import logging

class GitRemoteProgress(git.RemoteProgress):
    '''
    Git Progress bar
    '''
    OP_CODES = [
        "BEGIN",
        "CHECKING_OUT",
        "COMPRESSING",
        "COUNTING",
        "END",
        "FINDING_SOURCES",
        "RECEIVING",
        "RESOLVING",
        "WRITING",
    ]
    OP_CODE_MAP = {
        getattr(git.RemoteProgress, _op_code): _op_code for _op_code in OP_CODES
    }

    def __init__(self):
        super().__init__()
        self.progressbar = progress.Progress(
            progress.SpinnerColumn(),
            progress.TextColumn("[progress.description]{task.description}"),
            progress.BarColumn(),
            progress.TextColumn("[progress.percentage]{task.percentage:>3.0f}%"),
            "eta",
            progress.TimeRemainingColumn(),
            progress.TextColumn("{task.fields[message]}"),
            console=console.Console(),
            transient=False,
        )
        self.progressbar.start()
        self.active_task = None

    def __del__(self):
        self.progressbar.stop()

    @classmethod
    def get_curr_op(cls, op_code):
        """Get OP name from OP code."""
        # Remove BEGIN- and END-flag and get op name
        op_code_masked = op_code & cls.OP_MASK
        return cls.OP_CODE_MAP.get(op_code_masked, "?").title()

    def update(
        self,
        op_code,
        cur_count,
        max_count,
        message,
    ):
        # Start new bar on each BEGIN-flag
        if op_code & self.BEGIN:
            self.curr_op = self.get_curr_op(op_code)
            self.active_task = self.progressbar.add_task(
                description=self.curr_op,
                total=max_count,
                message=message,
            )

        self.progressbar.update(
            task_id=self.active_task,
            completed=cur_count,
            message=message,
        )

        # End progress monitoring on each END-flag
        if op_code & self.END:
            self.progressbar.update(
                task_id=self.active_task,
                message=f"[bright_black]{message}",
            )

def GitClone(Repo, Workspace):
    '''
    git clone repo to workspace

    Args:
        Repo[in]: Repo to clone
        Workspace[in]: Path of workspace to clone to
    Return:
        RetCode[in]: Return code from git
    '''
    logging.info('Start Cloning {}'.format(Repo))
    RetCode = 0
    try:
        git.Repo.clone_from(Repo, Workspace, progress=GitRemoteProgress())
    except:
        RetCode = -1

    return RetCode

def GitPush(RepoPath, RemoteName='origin', BranchName=None , Force=False, Tags=False):
    '''
    #todo: Test this function
    Push changes to the remote repository

    Args:
        RepoPath[in]: Path to the local repository
        RemoteName[in]: Name of the remote repository (default is 'origin')
        BranchName[in]: Name of the branch to push (default is 'main')
        Force[in]: Boolean flag to force push (default is False)
    Return:
        RetCode: Return code from git push (0 for success, -1 for failure)
    '''
    RetCode = 0
    try:
        repo = git.Repo(RepoPath)
        remote = repo.remote(name=RemoteName)
        
        if BranchName is None:
            BranchName = repo.active_branch.name
        
        remote.push(refspec=f'{BranchName}:{BranchName}', force=Force)
        if Tags:
            remote.push(refspec=f'{BranchName}:{BranchName}', force=Force, tags=True)
    except Exception as e:
        logging.error(f"Error pushing to remote: {e}")
        RetCode = -1

    return RetCode

def GitPull(RepoPath, RemoteName='origin', BranchName=None):
    '''
    #todo: Test this function

    Pull changes from the remote repository

    Args:
        RepoPath[in]: Path to the local repository
        RemoteName[in]: Name of the remote repository (default is 'origin')
        BranchName[in]: Name of the branch to pull (default is 'main')
    Return:
        RetCode: Return code from git pull (0 for success, -1 for failure)
    '''
    RetCode = 0
    try:
        repo = git.Repo(RepoPath)
        remote = repo.remote(name=RemoteName)
        
        if BranchName is None:
            BranchName = repo.active_branch.name
        
        remote.pull(BranchName)
    except Exception as e:
        logging.error(f"Error pulling from remote: {e}")
        RetCode = -1

    return RetCode

def GitAdd(RepoPath, FilePattern='.'):
    '''
    #todo: Test this function

    Stage files for commit in the repository.

    Args:
        RepoPath[in]: Path to the local repository
        FilePattern[in]: File pattern to add (default is all files)
    Return:
        RetCode: Return code from git add (0 for success, -1 for failure)
    '''
    RetCode = 0
    try:
        repo = git.Repo(RepoPath)
        repo.index.add(FilePattern)
    except Exception as e:
        logging.error(f"Error adding files: {e}")
        RetCode = -1
    return RetCode

def GitCommit(RepoPath, message):
    '''
    #todo: Test this function

    Commit staged changes to the repository.

    Args:
        RepoPath[in]: Path to the local repository
        message[in]: Commit message
    Return:
        RetCode: Return code from git commit (0 for success, -1 for failure)
    '''
    RetCode = 0
    try:
        repo = git.Repo(RepoPath)
        repo.index.commit(message)
    except Exception as e:
        logging.error(f"Error committing changes: {e}")
        RetCode = -1
    return RetCode

def EdkRepoClone(ProjectName, Workspace):
    '''
    Calls Edkrepo tool to clone project to workspace

    Args:
        ProjectName[in]: Project name to clone
        Workspace[in]: Path of workspace to clone to
    
    Return:
        RetCode: Return code from EdkRepo Tool
    '''
    Command = 'EdkRepo clone {} {}'.format(Workspace, ProjectName)
    logging.info('Run Command: {}'.format(Command))
    RetCode = call(Command)

    return RetCode


def GetLastOriginalCommitIds(RepoPath, NumOfCommits=100):
    '''
    Finds the Original Commit ID from repo and provides Commit Id and Original Commit ID
    If no original commit ID is found, the commit ID will be returned as None.
    Args:
        RepoPath[in]: Path to the repository
    
    Returns:
        Commit[in]: Last Commit Id of repository
        OrignalCommit[in]: Last Orignal Commit Id of repository
    '''
    Repo = git.Repo(RepoPath)
    # get last commits
    LastCommitMsg = Repo.git.log(f'-{NumOfCommits}')
    OrignalCommit = None
    Commit = None

    #search for orignal commit Id
    for line in LastCommitMsg.splitlines():
        if line.startswith('commit'):
            Commit = line.split(' ')[1]
            logging.info(line)
            logging.info(Commit)

        if 'Original commit hash:' in line:
            line = line.replace('Original commit hash:','')
            OrignalCommit = line.strip()
            break

    if OrignalCommit is None:
        Commit = None

    return Commit, OrignalCommit

def GitExport(SourceWorkspace, TargetWorkspace, RepoName, BaseCommitId, TargetCommitId, IniFile):
    '''
    Call Git Export to export source code for release

    Args:
        SourceWorkspace[in]: Path to Source Workspace
        TargetWorkspace[in]: Path to Target Workspace
        RepoName[in]: Name of repo
        BaseCommitId[in]: Base commit id
        TargetCommitId[in]: Target Commit Id
        IniFile[in]: ini file for git export
    
    Return:
        RetCode: Return code from Git Export
    '''
    SourceRepo = os.path.join(SourceWorkspace, RepoName)
    TargetRepo = os.path.join(TargetWorkspace, RepoName)
    
    if BaseCommitId == TargetCommitId:
        logging.info("No changes to export.")
        return
    
    
    Command = sys.executable
    Command +=' gitexport.py'
    Command += ' -c .\\IniFiles\\{}'.format(IniFile)
    Command += ' -l gitexport.log'
    Command += ' -v 10'
    Command += ' -q'
    Command += ' -s {}'.format(SourceRepo)
    Command += ' -t {}'.format(TargetRepo)
    Command += ' -B {}'.format(BaseCommitId)
    Command += ' -E {}'.format(TargetCommitId)

    logging.info('current CWD: ' + os.getcwd())

    logging.info('Run Command: {}'.format(Command))
    RetCode = call (Command)

    return RetCode

def GitLog(RepoPath, StartTag, EndTag, PrettyFormat):
    '''
    Get git log from repo
    Args:
        RepoPath[in]: Path to the repository
        StartTag[in]: Start tag for log
        EndTag[in]: End tag for log
        PrettyFormat[in]: Pretty format for log

    Returns:
        Log[in]: Git log
    '''
    Repo = git.Repo(RepoPath)
    Log = Repo.git.log(f'{StartTag}..{EndTag}', pretty=PrettyFormat, name_only=True)
    return Log

def IsRepo(path):
    '''
    Check if the given path is a valid Git repository.

    Args:
        path: Path to check.
    Returns:
        True if the path is a Git repository, False otherwise.
    '''
    try:
        # Attempt to initialize the repository
        git.Repo(path).git_dir
        return True
    except:
        return False

def GetOriginUrl(RepoPath):
    '''
    Get the origin URL of the Git repository.

    Args:
        RepoPath: Path to the Git repository.
    Returns:
        The origin URL of the repository.
    '''
    try:
        repo = git.Repo(RepoPath)
        origin_url = repo.remotes.origin.url
        return origin_url
    except Exception as e:
        logging.error(f"Error getting origin URL: {e}")
        return None