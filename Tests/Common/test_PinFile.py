import unittest
from unittest.mock import patch, MagicMock
from Tools.Common.PinFile import GetEdkRepoProject, GetTargetInfo

class TestPinFile(unittest.TestCase):
    @patch('xml.etree.ElementTree.parse')  # Mock ET.parse
    def test_GetEdkRepoProjectSuccess(self, MockEtParse):
        """
        Test GetEdkRepoProject function for successful project name retrieval.
        """
        # Mock the XML structure
        MockRoot = MagicMock()
        MockProjectInfo = MagicMock()
        MockProjectInfo.text = "TestProject"
        MockRoot.find.return_value = MockProjectInfo
        MockEtParse.return_value = MockRoot

        # Call the function
        PinPath = "C:\\path\\to\\pin.xml"
        ProjectName = GetEdkRepoProject(PinPath)

        # Assertions
        MockEtParse.assert_called_once_with(PinPath)  # Ensure the XML file was parsed
        MockRoot.find.assert_called_once_with('.//ProjectInfo//CodeName')  # Ensure the correct element was searched
        self.assertEqual(ProjectName, "TestProject")  # Ensure the project name is correct

    @patch('xml.etree.ElementTree.parse')  # Mock ET.parse
    def test_GetTargetInfoSuccess(self, MockEtParse):
        """
        Test GetTargetInfo function for successful branch and commit retrieval.
        """
        # Mock the XML structure
        MockRoot = MagicMock()
        MockSource0 = MagicMock()
        MockSource0.attrib = {
            'localRoot': 'TestRepo0',
            'commit': '0123abc',
            'branch': 'branch0'
        }
        MockSource1 = MagicMock()
        MockSource1.attrib = {
            'localRoot': 'TestRepo1',
            'commit': '123abc',
            'branch': 'main'
        }
        MockRoot.findall.return_value = [MockSource0, MockSource1]
        MockEtParse.return_value = MockRoot

        PinPath = "C:\\path\\to\\pin.xml"
        test_cases = [
            ("TestRepo1", "main", "123abc"),
            ("TestRepo0", "branch0", "0123abc"),
        ]

        for RepoName, ExpectedBranch, ExpectedCommit in test_cases:
            with self.subTest(RepoName=RepoName):
                #call the function
                Branch, Commit = GetTargetInfo(PinPath, RepoName)
                
                # Assertions
                self.assertEqual(Branch, ExpectedBranch)
                self.assertEqual(Commit, ExpectedCommit)

        self.assertEqual(MockEtParse.call_count, len(test_cases))
        self.assertEqual(MockRoot.findall.call_count, len(test_cases))

    @patch('xml.etree.ElementTree.parse')  # Mock ET.parse
    def test_GetTargetInfoRepoNotFound(self, MockEtParse):
        """
        Test GetTargetInfo function when the repository is not found in the XML.
        """
        # Mock the XML structure
        MockRoot = MagicMock()
        MockRoot.findall.return_value = []  # Simulate no matching repositories
        MockEtParse.return_value = MockRoot

        # Call the function
        PinPath = "C:\\path\\to\\pin.xml"
        RepoName = "NonExistentRepo"
        Branch, Commit = GetTargetInfo(PinPath, RepoName)

        # Assertions
        MockEtParse.assert_called_once_with(PinPath)  # Ensure the XML file was parsed
        MockRoot.findall.assert_called_once_with('.//Combination//Source')  # Ensure the correct elements were searched
        self.assertIsNone(Branch)  # Ensure branch is None when repo is not found
        self.assertIsNone(Commit)  # Ensure commit is None when repo is not found

if __name__ == '__main__':  # pragma: no cover
    unittest.main()