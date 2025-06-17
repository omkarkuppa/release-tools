import unittest
from unittest.mock import patch, mock_open
from Tools.Common.UserConfig import GetUserConfig
import os

class TestGetUserConfig(unittest.TestCase):
    @patch('os.path.exists')  # Mock os.path.exists
    @patch('builtins.open', new_callable=mock_open, read_data='Workspace: C:\\Workspace\nCrTools: C:\\CrTools\n7Zip: C:\\7Zip\n')
    @patch('yaml.safe_load')  # Mock yaml.safe_load
    def test_GetUserConfigSuccess(self, MockYamlLoad, MockOpenFile, MockPathExists):
        """
        Test GetUserConfig function for successful configuration loading.
        """
        # Mock os.path.exists to return True for all paths
        MockPathExists.return_value = True

        # Mock yaml.safe_load to return a valid configuration
        MockYamlLoad.return_value = {
            'Workspace': 'C:\\Workspace',
            'CrTools': 'C:\\CrTools',
            '7Zip': 'C:\\7Zip'
        }

        # Compute the expected absolute path for UserConfig.yaml
        DirPath =os.path.join(os.path.dirname(__file__), '..\\..\\Tools\\Common\\')
        
        ExpectedPath = os.path.abspath(os.path.join(DirPath, '..\\UserConfig.yaml'))

        # Call the function
        UserConfig = GetUserConfig()

        # Assertions
        MockOpenFile.assert_called_once_with(ExpectedPath, 'r')  # Ensure the file was opened
        MockYamlLoad.assert_called_once()  # Ensure YAML was loaded
        self.assertEqual(UserConfig['Workspace'], 'C:\\Workspace')
        self.assertEqual(UserConfig['CrTools'], 'C:\\CrTools')
        self.assertEqual(UserConfig['7Zip'], 'C:\\7Zip')

    @patch('os.path.exists')
    def test_UserConfigFileMissing(self, MockPathExists):
        """
        Test GetUserConfig function when UserConfig.yaml is missing.
        """
        # Mock os.path.exists to return False for the UserConfig.yaml file
        MockPathExists.side_effect = lambda Path: False if 'UserConfig.yaml' in Path else True

        # Assert that an AssertionError is raised
        with self.assertRaises(AssertionError) as Context:
            GetUserConfig()
        self.assertEqual(str(Context.exception), "UserConfig.yaml doesn't exist")

    @patch('os.path.exists')
    @patch('builtins.open', new_callable=mock_open, read_data='Workspace: C:\\Workspace\nCrTools: C:\\CrTools\n7Zip: C:\\7Zip\n')
    @patch('yaml.safe_load')
    def test_WorkspacePathMissing(self, MockYamlLoad, MockOpenFile, MockPathExists):
        """
        Test GetUserConfig function when the Workspace path is missing.
        """
        # Mock os.path.exists to return False for the Workspace path
        def PathExistsSideEffect(Path):
            if 'Workspace' in Path:
                return False
            return True
        MockPathExists.side_effect = PathExistsSideEffect

        # Mock yaml.safe_load to return a valid configuration
        MockYamlLoad.return_value = {
            'Workspace': 'C:\\Workspace',
            'CrTools': 'C:\\CrTools',
            '7Zip': 'C:\\7Zip'
        }

        # Assert that an AssertionError is raised
        with self.assertRaises(AssertionError) as Context:
            GetUserConfig()
        self.assertEqual(str(Context.exception), "UserConfig.yaml, Workspace Path doesn't exist")

if __name__ == '__main__':  # pragma: no cover
    unittest.main()