import unittest
from unittest.mock import patch, MagicMock, call
import sys

from Tools.Common import GitHelper

class TestGitHelper(unittest.TestCase):
    @patch('Tools.Common.GitHelper.git.Repo')
    def test_IsRepo_true(self, MockRepo):
        MockRepo.return_value.git_dir = '/some/path/.git'
        self.assertTrue(GitHelper.IsRepo('/some/path'))
        MockRepo.assert_called_once_with('/some/path')

    @patch('Tools.Common.GitHelper.git.Repo', side_effect=Exception("Not a repo"))
    def test_IsRepo_false(self, MockRepo):
        self.assertFalse(GitHelper.IsRepo('/bad/path'))
        MockRepo.assert_called_once_with('/bad/path')

    @patch('Tools.Common.GitHelper.git.Repo')
    def test_GetOriginUrl_success(self, MockRepo):
        mock_repo = MagicMock()
        mock_repo.remotes.origin.url = 'https://github.com/example/repo.git'
        MockRepo.return_value = mock_repo
        url = GitHelper.GetOriginUrl('/repo')
        self.assertEqual(url, 'https://github.com/example/repo.git')
        MockRepo.assert_called_once_with('/repo')

    @patch('Tools.Common.GitHelper.git.Repo', side_effect=Exception("No origin"))
    def test_GetOriginUrl_fail(self, MockRepo):
        url = GitHelper.GetOriginUrl('/repo')
        self.assertIsNone(url)
        MockRepo.assert_called_once_with('/repo')

    @patch('Tools.Common.GitHelper.git.Repo')
    def test_GetLastOriginalCommitIds(self, MockRepo):
        mock_repo = MagicMock()
        mock_repo.git.log.return_value = (
            "commit abcdef1234567890\n"
            "Author: Test\n"
            "Original commit hash: 1234567890abcdef\n"
        )
        MockRepo.return_value = mock_repo
        commit, orig_commit = GitHelper.GetLastOriginalCommitIds('/repo')
        self.assertEqual(commit, 'abcdef1234567890')
        self.assertEqual(orig_commit, '1234567890abcdef')

    @patch('Tools.Common.GitHelper.git.Repo')
    def test_GetLastOriginalCommitIdsMultCommits(self, MockRepo):
        mock_repo = MagicMock()
        mock_repo.git.log.return_value = (
            "commit abcdef1234567899\n"
            "Author: Test1\n"
            "commit abcdef1234567898\n"
            "Author: Test2\n"
            "commit abcdef1234567890\n"
            "Author: Test\n"
            "Original commit hash: 1234567890abcdef\n"
        )
        MockRepo.return_value = mock_repo
        commit, orig_commit = GitHelper.GetLastOriginalCommitIds('/repo')
        self.assertEqual(commit, 'abcdef1234567890')
        self.assertEqual(orig_commit, '1234567890abcdef')
        
    @patch('Tools.Common.GitHelper.git.Repo')
    def test_GetLastOriginalCommitIdsNoOriginalCommit(self, MockRepo):
        mock_repo = MagicMock()
        mock_repo.git.log.return_value = (
            "commit abcdef1234567899\n"
            "Author: Test1\n"
            "commit abcdef1234567898\n"
            "Author: Test2\n"
            "commit abcdef1234567890\n"
            "Author: Test\n"
        )
        MockRepo.return_value = mock_repo
        commit, orig_commit = GitHelper.GetLastOriginalCommitIds('/repo')
        self.assertEqual(commit, None)
        self.assertEqual(orig_commit, None)

    @patch('Tools.Common.GitHelper.git.Repo')
    def test_GitLog(self, MockRepo):
        mock_repo = MagicMock()
        mock_repo.git.log.return_value = "log output"
        MockRepo.return_value = mock_repo
        log = GitHelper.GitLog('/repo', 'v1.0', 'v2.0', 'oneline')
        self.assertEqual(log, "log output")
        MockRepo.assert_called_once_with('/repo')
        mock_repo.git.log.assert_called_once_with('v1.0..v2.0', pretty='oneline', name_only=True)

    @patch('Tools.Common.GitHelper.git.Repo')
    def test_GitPush_success(self, MockRepo):
        mock_repo = MagicMock()
        mock_remote = MagicMock()
        mock_repo.remote.return_value = mock_remote
        mock_repo.active_branch.name = 'main'
        MockRepo.return_value = mock_repo
        ret = GitHelper.GitPush('/repo')
        self.assertEqual(ret, 0)
        mock_repo.remote.assert_called_once_with(name='origin')
        mock_remote.push.assert_called_once()

    @patch('Tools.Common.GitHelper.git.Repo', side_effect=Exception("Push failed"))
    def test_GitPush_fail(self, MockRepo):
        ret = GitHelper.GitPush('/repo')
        self.assertEqual(ret, -1)

    @patch('Tools.Common.GitHelper.git.Repo')
    def test_GitPush_with_tags(self, MockRepo):
        # Setup mock repo and remote
        mock_repo = MagicMock()
        mock_remote = MagicMock()
        mock_repo.remote.return_value = mock_remote
        mock_repo.active_branch.name = 'main'
        MockRepo.return_value = mock_repo

        # Call GitPush with Tags=True
        ret = GitHelper.GitPush('/repo', RemoteName='origin', BranchName=None, Force=True, Tags=True)

        # Should return 0 (success)
        self.assertEqual(ret, 0)
        # Should call push twice: once for branch, once for tags
        self.assertEqual(mock_remote.push.call_count, 2)
        # Check the calls
        mock_remote.push.assert_any_call(refspec='main:main', force=True)
        mock_remote.push.assert_any_call(refspec='main:main', force=True, tags=True)


    @patch('Tools.Common.GitHelper.git.Repo')
    def test_GitClone_success(self, MockRepo):
        with patch('Tools.Common.GitHelper.GitRemoteProgress') as MockProgress:
            ret = GitHelper.GitClone('https://github.com/example/repo.git', '/workspace')
            self.assertEqual(ret, 0)
            MockRepo.clone_from.assert_called_once()

    @patch('Tools.Common.GitHelper.git.Repo.clone_from', side_effect=Exception("Clone failed"))
    def test_GitClone_fail(self, MockClone):
        with patch('Tools.Common.GitHelper.GitRemoteProgress'):
            ret = GitHelper.GitClone('https://github.com/example/repo.git', '/workspace')
            self.assertEqual(ret, -1)

    @patch('Tools.Common.GitHelper.call')
    def test_EdkRepoClone(self, MockCall):
        MockCall.return_value = 0
        ret = GitHelper.EdkRepoClone('Project', '/workspace')
        self.assertEqual(ret, 0)
        MockCall.assert_called_once()

    @patch('Tools.Common.GitHelper.call')
    def test_GitExport(self, MockCall):
        MockCall.return_value = 0
        ret = GitHelper.GitExport('src', 'dst', 'repo', 'abc', 'def', 'ini')
        self.assertEqual(ret, 0)
        self.assertTrue(MockCall.called)

    @patch('Tools.Common.GitHelper.call')
    def test_GitExport_no_changes(self, MockCall):
        ret = GitHelper.GitExport('src', 'dst', 'repo', 'abc', 'abc', 'ini')
        self.assertIsNone(ret)
        MockCall.assert_not_called()

if __name__ == '__main__':  # pragma: no cover
    unittest.main()