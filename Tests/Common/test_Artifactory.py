import unittest
from unittest.mock import patch, MagicMock, call
import os

from Tools.Common.Artifactory import (
    GetLabelFormats,
    DownloadAndSaveFile,
    DownloadAndExtractFiles,
    DownloadAndExtractPath,
    GetArtifactoryFiles,
)

class TestArtifactory(unittest.TestCase):
    def test_GetLabelFormats(self):
        label = "FOO_BAR.BAZ"
        period, underscore = GetLabelFormats(label)
        self.assertEqual(period, "FOO.BAR.BAZ")
        self.assertEqual(underscore, "FOO_BAR_BAZ")

    @patch('Tools.Common.Artifactory.DownloadFile')
    @patch('os.makedirs')
    def test_DownloadAndSaveFile(self, MockMakedirs, MockDownloadFile):
        SaveFile = "folder/file.txt"
        ArtFileUrl = "http://example.com/file.txt"
        Workspace = "C:\\workspace"
        Username = "testuser"
        Password = "testpass"
        
        DownloadAndSaveFile(SaveFile, ArtFileUrl, Workspace, Username, Password)
        
        expected_path = os.path.join(Workspace, SaveFile)
        MockMakedirs.assert_called_once_with(os.path.dirname(expected_path), exist_ok=True)
        MockDownloadFile.assert_called_once_with(ArtFileUrl, expected_path, Username, Password)

    @patch('Tools.Common.Artifactory.DownloadFile')
    @patch('os.makedirs')
    def test_DownloadAndSaveFile_no_auth(self, MockMakedirs, MockDownloadFile):
        SaveFile = "folder/file.txt"
        ArtFileUrl = "http://example.com/file.txt"
        Workspace = "C:\\workspace"
        
        DownloadAndSaveFile(SaveFile, ArtFileUrl, Workspace)
        
        expected_path = os.path.join(Workspace, SaveFile)
        MockMakedirs.assert_called_once_with(os.path.dirname(expected_path), exist_ok=True)
        MockDownloadFile.assert_called_once_with(ArtFileUrl, expected_path, None, None)

    @patch('Tools.Common.Artifactory.shutil.copy')
    @patch('os.makedirs')
    @patch('Tools.Common.Artifactory.Extract7z')
    @patch('Tools.Common.Artifactory.DownloadFile')
    def test_DownloadAndExtractFiles(self, MockDownloadFile, MockExtract7z, MockMakedirs, MockShutilCopy):
        ArtFile = {
            'ExtractFiles': [
                {'ZipFile': 'foo_{LabelPeriod}.txt', 'SaveFile': 'bar_{LabelUnderscore}.txt'},
                {'ZipFile': 'baz_{LabelPeriod}.txt', 'SaveFile': 'qux_{LabelUnderscore}.txt'}
            ]
        }
        ArtFileUrl = "http://example.com/archive.7z"
        Path7Zip = "C:\\7zip\\7z.exe"
        Workspace = "C:\\workspace"
        TempWorkspace = "C:\\temp"
        Label = "LABEL_1"
        Username = "testuser"
        Password = "testpass"
        
        DownloadAndExtractFiles(ArtFile, ArtFileUrl, Path7Zip, Workspace, TempWorkspace, Label, Username, Password)
        
        temp_file_name = os.path.basename(ArtFileUrl)
        temp_file_path = os.path.join(TempWorkspace, temp_file_name)
        zip_workspace = os.path.join(TempWorkspace, os.path.splitext(temp_file_name)[0])
        
        MockDownloadFile.assert_called_once_with(ArtFileUrl, temp_file_path, Username, Password)
        MockExtract7z.assert_called_once_with(Path7Zip, temp_file_path, zip_workspace)
        
        # Check makedirs and copy called for each file
        calls_makedirs = [
            call(os.path.dirname(os.path.join(Workspace, 'bar_LABEL_1.txt')), exist_ok=True),
            call(os.path.dirname(os.path.join(Workspace, 'qux_LABEL_1.txt')), exist_ok=True)
        ]
        calls_copy = [
            call(os.path.join(zip_workspace, 'foo_LABEL.1.txt'), os.path.join(Workspace, 'bar_LABEL_1.txt')),
            call(os.path.join(zip_workspace, 'baz_LABEL.1.txt'), os.path.join(Workspace, 'qux_LABEL_1.txt'))
        ]
        MockMakedirs.assert_has_calls(calls_makedirs, any_order=True)
        MockShutilCopy.assert_has_calls(calls_copy, any_order=True)

    @patch('Tools.Common.Artifactory.shutil.copy')
    @patch('os.makedirs')
    @patch('Tools.Common.Artifactory.Extract7z')
    @patch('Tools.Common.Artifactory.DownloadFile')
    def test_DownloadAndExtractFiles_no_auth(self, MockDownloadFile, MockExtract7z, MockMakedirs, MockShutilCopy):
        ArtFile = {
            'ExtractFiles': [
                {'ZipFile': 'foo_{LabelPeriod}.txt', 'SaveFile': 'bar_{LabelUnderscore}.txt'}
            ]
        }
        ArtFileUrl = "http://example.com/archive.7z"
        Path7Zip = "C:\\7zip\\7z.exe"
        Workspace = "C:\\workspace"
        TempWorkspace = "C:\\temp"
        Label = "LABEL_1"
        
        DownloadAndExtractFiles(ArtFile, ArtFileUrl, Path7Zip, Workspace, TempWorkspace, Label)
        
        temp_file_name = os.path.basename(ArtFileUrl)
        temp_file_path = os.path.join(TempWorkspace, temp_file_name)
        
        MockDownloadFile.assert_called_once_with(ArtFileUrl, temp_file_path, None, None)


    @patch('Tools.Common.Artifactory.Extract7z')
    @patch('Tools.Common.Artifactory.DownloadFile')
    def test_DownloadAndExtractPath(self, MockDownloadFile, MockExtract7z):
        ExtractPath = "some/folder"
        ArtFileUrl = "http://example.com/archive.7z"
        Path7Zip = "C:\\7zip\\7z.exe"
        Workspace = "C:\\workspace"
        TempWorkspace = "C:\\temp"
        Username = "testuser"
        Password = "testpass"
        
        DownloadAndExtractPath(ExtractPath, ArtFileUrl, Path7Zip, Workspace, TempWorkspace, Username, Password)
        
        temp_file_name = os.path.basename(ArtFileUrl)
        temp_file_path = os.path.join(TempWorkspace, temp_file_name)
        unzip_path = os.path.join(Workspace, ExtractPath)
        
        MockDownloadFile.assert_called_once_with(ArtFileUrl, temp_file_path, Username, Password)
        MockExtract7z.assert_called_once_with(Path7Zip, temp_file_path, unzip_path)

    @patch('Tools.Common.Artifactory.Extract7z')
    @patch('Tools.Common.Artifactory.DownloadFile')
    def test_DownloadAndExtractPath_no_auth(self, MockDownloadFile, MockExtract7z):
        ExtractPath = "some/folder"
        ArtFileUrl = "http://example.com/archive.7z"
        Path7Zip = "C:\\7zip\\7z.exe"
        Workspace = "C:\\workspace"
        TempWorkspace = "C:\\temp"
        
        DownloadAndExtractPath(ExtractPath, ArtFileUrl, Path7Zip, Workspace, TempWorkspace)
        
        temp_file_name = os.path.basename(ArtFileUrl)
        temp_file_path = os.path.join(TempWorkspace, temp_file_name)
        
        MockDownloadFile.assert_called_once_with(ArtFileUrl, temp_file_path, None, None)



    @patch('Tools.Common.Artifactory.DownloadAndExtractPath')
    @patch('Tools.Common.Artifactory.DownloadAndExtractFiles')
    @patch('Tools.Common.Artifactory.DownloadAndSaveFile')
    @patch('Tools.Common.Artifactory.FindUrlBaseOffStr')
    def test_GetArtifactoryFiles(self, MockFindUrl, MockDownloadAndSaveFile, MockDownloadAndExtractFiles, MockDownloadAndExtractPath):
        PlatConfig = {
            'Artifactory': {
                'Path': 'http://artifactory.example.com',
                'Auth': True,
                'Files': [
                    {'FileDir': 'dir1', 'FileName': 'file1', 'SaveFile': 'save1'},
                    {'FileDir': 'dir2', 'FileName': 'file2', 'ExtractFiles': [{'ZipFile': 'zip', 'SaveFile': 'save2'}]},
                    {'FileDir': 'dir3', 'FileName': 'file3', 'ExtractPath': 'extract_here'}
                ]
            }
        }
        UserConfig = {'7Zip': 'C:\\7zip\\7z.exe', 'UserName': 'testuser'}
        FilesKey = 'Files'
        Label = 'LABEL_1'
        Workspace = "C:\\workspace"
        TempWorkspace = "C:\\temp"
        Username = "testuser"
        Password = "testpass"
        
        # Mock FindUrlBaseOffStr to return a different URL each call
        MockFindUrl.side_effect = [
            'http://artifactory.example.com/LABEL_1',  # LabelUrl
            'http://artifactory.example.com/LABEL_1/dir1',  # ArtFileDirUrl 1
            'http://artifactory.example.com/LABEL_1/dir1/file1',  # ArtFileUrl 1
            'http://artifactory.example.com/LABEL_1/dir2',  # ArtFileDirUrl 2
            'http://artifactory.example.com/LABEL_1/dir2/file2',  # ArtFileUrl 2
            'http://artifactory.example.com/LABEL_1/dir3',  # ArtFileDirUrl 3
            'http://artifactory.example.com/LABEL_1/dir3/file3',  # ArtFileUrl 3
        ]
        
        GetArtifactoryFiles(PlatConfig, UserConfig, FilesKey, Label, Workspace, TempWorkspace, Password)
        
        # Check that each handler was called with the right parameters including auth
        MockDownloadAndSaveFile.assert_called_once_with('save1', 'http://artifactory.example.com/LABEL_1/dir1/file1', Workspace, Username, Password)
        MockDownloadAndExtractFiles.assert_called_once()
        MockDownloadAndExtractPath.assert_called_once()
        
        # Verify FindUrlBaseOffStr was called with authentication
        expected_calls = [
            call('http://artifactory.example.com', 'LABEL_1', Username, Password),
            call('http://artifactory.example.com/LABEL_1', 'dir1', Username, Password),
            call('http://artifactory.example.com/LABEL_1/dir1', 'file1', Username, Password),
            call('http://artifactory.example.com/LABEL_1', 'dir2', Username, Password),
            call('http://artifactory.example.com/LABEL_1/dir2', 'file2', Username, Password),
            call('http://artifactory.example.com/LABEL_1', 'dir3', Username, Password),
            call('http://artifactory.example.com/LABEL_1/dir3', 'file3', Username, Password),
        ]
        MockFindUrl.assert_has_calls(expected_calls)



    @patch('Tools.Common.Artifactory.DownloadAndExtractPath')
    @patch('Tools.Common.Artifactory.DownloadAndExtractFiles')
    @patch('Tools.Common.Artifactory.DownloadAndSaveFile')
    @patch('Tools.Common.Artifactory.FindUrlBaseOffStr')
    def test_GetArtifactoryFiles_no_auth(self, MockFindUrl, MockDownloadAndSaveFile, MockDownloadAndExtractFiles, MockDownloadAndExtractPath):
        PlatConfig = {
            'Artifactory': {
                'Path': 'http://artifactory.example.com',
                'Files': [
                    {'FileDir': 'dir1', 'FileName': 'file1', 'SaveFile': 'save1'}
                ]
            }
        }
        UserConfig = {'7Zip': 'C:\\7zip\\7z.exe'}
        FilesKey = 'Files'
        Label = 'LABEL_1'
        Workspace = "C:\\workspace"
        TempWorkspace = "C:\\temp"
        
        # Mock FindUrlBaseOffStr to return URLs
        MockFindUrl.side_effect = [
            'http://artifactory.example.com/LABEL_1',  # LabelUrl
            'http://artifactory.example.com/LABEL_1/dir1',  # ArtFileDirUrl 1
            'http://artifactory.example.com/LABEL_1/dir1/file1',  # ArtFileUrl 1
        ]
        
        GetArtifactoryFiles(PlatConfig, UserConfig, FilesKey, Label, Workspace, TempWorkspace)
        
        # Check that handlers were called without authentication
        MockDownloadAndSaveFile.assert_called_once_with('save1', 'http://artifactory.example.com/LABEL_1/dir1/file1', Workspace, None, None)
        
        # Verify FindUrlBaseOffStr was called without authentication
        expected_calls = [
            call('http://artifactory.example.com', 'LABEL_1', None, None),
            call('http://artifactory.example.com/LABEL_1', 'dir1', None, None),
            call('http://artifactory.example.com/LABEL_1/dir1', 'file1', None, None),
        ]
        MockFindUrl.assert_has_calls(expected_calls)

if __name__ == '__main__': # pragma: no cover
    unittest.main()