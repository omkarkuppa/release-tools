import yaml
import os

def GetUserConfig():
    '''
    Reads User Config Yaml file

    Return:
        UserConfig: User Config from yaml file
    '''
    UserFilePath = os.path.join(os.path.dirname(__file__),'..\\UserConfig.yaml')
    UserFilePath = os.path.abspath(UserFilePath)
    print(UserFilePath)
    assert os.path.exists(UserFilePath), "UserConfig.yaml doesn't exist"
    with open(UserFilePath, 'r') as file:
        UserConfig = yaml.safe_load(file)

    assert os.path.exists(UserConfig['Workspace']), "UserConfig.yaml, Workspace Path doesn't exist"
    assert os.path.exists(UserConfig['CrTools']), "UserConfig.yaml, CrTools path doesn't exist"
    assert os.path.exists(UserConfig['7Zip']), "UserConfig.yaml, 7zip path doesn't exist"

    return UserConfig

    