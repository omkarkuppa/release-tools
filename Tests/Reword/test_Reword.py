import unittest
from unittest.mock import patch, mock_open
from Tools.Reword.reword import main
from io import StringIO
import sys
import os

FileDir = os.path.dirname(__file__)

class TestRewordScript(unittest.TestCase):
    @patch('sys.argv', ['reword.py', 'file.log'])  # Mock the command-line arguments
    @patch('builtins.open', new_callable=mock_open, read_data="""Commit: 123abc
Author: John Doe
Date: 2023-05-13
This is a test commit message.
Attestation-link: https://example.com
Tracker-link: https://tracker.example.com
[Changed Files]
file1.txt
file2.txt
""")  # Mock the log file content
    @patch('os.environ', {'GIT_COMMIT': '123abc'})  # Mock the GIT_COMMIT environment variable
    def test_reword_script2(self, MockOpenFile):
        """
        Test the reword script for generating a new commit message.
        """
        CapturedOutput = StringIO()
        sys.stdout = CapturedOutput

        # Import the script and execute the main function
        main()
        sys.stdout = sys.__stdout__
        # Get the printed output
        output = CapturedOutput.getvalue()

        # Expected output (filtered commit message)
        expected_output = "This is a test commit message.\n"

        # Assertions
        MockOpenFile.assert_called_once_with('file.log', 'r')  # Ensure the file was opened
        self.assertIn(expected_output, output)  # Ensure the output matches the expected commit message
    
    
    @patch('sys.argv', ['reword.py', os.path.join(FileDir,'.\\StagingLogs\\MultipleCommit.log')])  # Mock the command-line arguments
    @patch('os.environ', {'GIT_COMMIT': 'f3dc8cb6229aee0b0201fede41c6242bc2544671'})  # Mock the GIT_COMMIT environment variable
    def test_reword_script3(self):
        """
        Test the reword script for generating a new commit message.
        """
        CapturedOutput = StringIO()
        sys.stdout = CapturedOutput

        # Import the script and execute the main function
        main()
        sys.stdout = sys.__stdout__
        # Get the printed output
        output = CapturedOutput.getvalue()

        # Expected output (filtered commit message)
        expected_output = '''[CWF-AP A0 PO][ICCCI][RAS][B0 TI] SPD cannot recover successfully at SPD2/3

[Issue Description]
Error injection at socket0, MC3, mapping to SPD2 leads to unrecovery of SPD.

[Resolution]
- I3C to SMBUS instance mapping is incorrect in case of CWF.
- It should align with GNR instead of SRF since SPDs are allocated in die 9 & die 11

Package/Module:
ServerRasPkg

[Impacted Platform]
CWF

Hsd-es-id: 16027133539

Original commit date: Fri Mar 28 22:20:37 2025 +0530
Change-Id: Id33357f7fbf1acf82f32c41113eb1ff8b06a5616
Original commit hash: 4213cfebd6abfc0d4d47a20001649e0a0c167546'''

        # Assertions
        self.assertIn(expected_output, output)  # Ensure the output matches the expected commit message

if __name__ == '__main__':  # pragma: no cover
    unittest.main()