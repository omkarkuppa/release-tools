import unittest
from unittest.mock import patch
from Tools.Common.ZipHelper import Compress7z, Extract7z

class TestZipHelper(unittest.TestCase):
    @patch('Tools.Common.ZipHelper.call')  # Mock the subprocess call
    def test_Compress7zSuccess(self, MockCall):
        """
        Test Compress7z function for successful compression.
        """
        # Mock the return value of subprocess.call
        MockCall.return_value = 0

        # Define test inputs
        ToolPath = "C:\\7z\\7z.exe"
        SourcePath = "C:\\source\\folder"
        ZipFilePath = "C:\\output\\archive.7z"

        # Call the function
        RetCode = Compress7z(ToolPath, SourcePath, ZipFilePath)

        # Assertions
        MockCall.assert_called_once_with(
            f'C:\\7z\\7z.exe a "{ZipFilePath}" "{SourcePath}"'
        )
        self.assertEqual(RetCode, 0)

    @patch('Tools.Common.ZipHelper.call')  # Mock the subprocess call
    def test_Compress7zFailure(self, MockCall):
        """
        Test Compress7z function for failed compression.
        """
        # Mock the return value of subprocess.call
        MockCall.return_value = 1

        # Define test inputs
        ToolPath = "C:\\7z\\7z.exe"
        SourcePath = "C:\\source\\folder"
        ZipFilePath = "C:\\output\\archive.7z"

        # Call the function
        RetCode = Compress7z(ToolPath, SourcePath, ZipFilePath)

        # Assertions
        MockCall.assert_called_once_with(
            f'C:\\7z\\7z.exe a "{ZipFilePath}" "{SourcePath}"'
        )
        self.assertEqual(RetCode, 1)

    @patch('Tools.Common.ZipHelper.call')  # Mock the subprocess call
    def test_Extract7zSuccess(self, MockCall):
        """
        Test Extract7z function for successful extraction.
        """
        # Mock the return value of subprocess.call
        MockCall.return_value = 0

        # Define test inputs
        ToolPath = "C:\\7z\\7z.exe"
        ZipFilePath = "C:\\output\\archive.7z"
        DestPath = "C:\\destination\\folder"

        # Call the function
        RetCode = Extract7z(ToolPath, ZipFilePath, DestPath)

        # Assertions
        MockCall.assert_called_once_with(
            f'C:\\7z\\7z.exe x "{ZipFilePath}" -aoa -o"{DestPath}" '
        )
        self.assertEqual(RetCode, 0)

    @patch('Tools.Common.ZipHelper.call')  # Mock the subprocess call
    def test_Extract7zFailure(self, MockCall):
        """
        Test Extract7z function for failed extraction.
        """
        # Mock the return value of subprocess.call
        MockCall.return_value = 1

        # Define test inputs
        ToolPath = "C:\\7z\\7z.exe"
        ZipFilePath = "C:\\output\\archive.7z"
        DestPath = "C:\\destination\\folder"

        # Call the function
        RetCode = Extract7z(ToolPath, ZipFilePath, DestPath)

        # Assertions
        MockCall.assert_called_once_with(
            f'C:\\7z\\7z.exe x "{ZipFilePath}" -aoa -o"{DestPath}" '
        )
        self.assertEqual(RetCode, 1)

if __name__ == '__main__':  # pragma: no cover
    unittest.main()