import yaml
import os

def GetPlatformConfig(Platform):
    '''
    Reads Platform Config Yaml

    Return:
        PlatConfig: Platform Config from yaml
    '''
    PlatFile = '..\\Platforms\\{}.yaml'.format(Platform)
    PlatFilePath = os.path.join(os.path.dirname(__file__), PlatFile)
    PlatFilePath = os.path.abspath(PlatFilePath)
    assert os.path.exists(PlatFilePath), "Platform config doesn't exist for {}.".format(Platform)
    with open(PlatFilePath, 'r') as file:
        PlatConfig = yaml.safe_load(file)
    
    return PlatConfig


def GetCeRepoField(PlatConfig, RepoName, Field):
    '''
    Get the specified field value from the specified CE repo
    Args:
        PlatConfig[in]: Platform Configuration
        RepoName[in]: Name of the repo
        Field[in]: Field to retrieve
    Return:
        FieldValue: Value of the specified field
    '''
    FieldValue = None
    for Repo in PlatConfig['CERepos']:
        if Repo['Name'] == RepoName:
            if Field not in Repo:
                raise KeyError(f"Field '{Field}' not found in repo '{RepoName}'")
            FieldValue = Repo[Field]
            break
    return FieldValue