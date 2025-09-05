import unittest
from unittest.mock import patch, mock_open
from Tools.Common.PlatformConfig import GetPlatformConfig
from Tools.Common.PlatformConfig import GetCeRepoField

import os

class TestGetPlatformConfig(unittest.TestCase):
    @patch('os.path.exists')  # Mock os.path.exists
    @patch('builtins.open', new_callable=mock_open, read_data='ProgramTag: PTL\nProgramName: PantherLake\n')
    @patch('yaml.safe_load')  # Mock yaml.safe_load
    def test_GetPlatformConfigSuccess(self, MockYamlLoad, MockOpenFile, MockPathExists):
        """
        Test GetPlatformConfig function for successful configuration loading.
        """
        # Mock os.path.exists to return True for the platform file
        MockPathExists.return_value = True

        # Mock yaml.safe_load to return a valid configuration
        MockYamlLoad.return_value = {
            'ProgramTag': 'PTL',
            'ProgramName': 'PantherLake'
        }

        # Compute the expected absolute path for the platform file
        Platform = 'PTL'
        DirPath =os.path.join(os.path.dirname(__file__), '..\\..\\Tools\\Common\\')

        ExpectedPath = os.path.abspath(os.path.join(DirPath, '..\\Platforms\\{}.yaml'.format(Platform)))


        # Call the function
        PlatformConfig = GetPlatformConfig(Platform)

        # Assertions
        MockOpenFile.assert_called_once_with(ExpectedPath, 'r')  # Ensure the file was opened with the correct path
        MockYamlLoad.assert_called_once()  # Ensure YAML was loaded
        self.assertEqual(PlatformConfig['ProgramTag'], 'PTL')
        self.assertEqual(PlatformConfig['ProgramName'], 'PantherLake')

    @patch('os.path.exists')
    def test_PlatformConfigFileMissing(self, MockPathExists):
        """
        Test GetPlatformConfig function when the platform config file is missing.
        """
        # Mock os.path.exists to return False for the platform file
        MockPathExists.side_effect = lambda Path: False if 'PTL.yaml' in Path else True

        # Assert that an AssertionError is raised
        with self.assertRaises(AssertionError) as Context:
            GetPlatformConfig('PTL')
        self.assertEqual(str(Context.exception), "Platform config doesn't exist for PTL.")

class TestGetCeRepoField(unittest.TestCase):
    def setUp(self):
        self.plat_config = {
            'CERepos': [
                {'Name': 'RepoA', 'Url': 'https://repoA.git', 'Branch': 'main'},
                {'Name': 'RepoB', 'Url': 'https://repoB.git', 'Branch': 'dev'}
            ]
        }

    def test_field_found(self):
        value = GetCeRepoField(self.plat_config, 'RepoA', 'Url')
        self.assertEqual(value, 'https://repoA.git')

    def test_field_not_found_raises_keyerror(self):
        with self.assertRaises(KeyError) as context:
            GetCeRepoField(self.plat_config, 'RepoA', 'NonExistentField')
        self.assertIn("Field 'NonExistentField' not found in repo 'RepoA'", str(context.exception))


    def test_repo_not_found(self):
        value = GetCeRepoField(self.plat_config, 'RepoC', 'Url')
        self.assertIsNone(value)

    def test_field_found_other_repo(self):
        value = GetCeRepoField(self.plat_config, 'RepoB', 'Branch')
        self.assertEqual(value, 'dev')


if __name__ == '__main__':  # pragma: no cover
    unittest.main()